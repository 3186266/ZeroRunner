"""ZeroRunner 后端网关 —— 复用 ha-leapmotor-cn 的零跑中国云协议。

直接 import 上游仓库的 `poller.api_client`(纯 Python, 不依赖 Home Assistant),
对外暴露一组简洁的 REST/JSON 接口给 iOS 客户端调用:

    POST /api/send_code        {phone}                 -> 发短信验证码
    POST /api/login            {phone, sms_code, pwd}  -> 登录(短信验证码 + 操作密码)
    GET  /api/vehicles                            -> 车辆列表
    GET  /api/state?vin=...                     -> 一帧车况(电池/定位/门窗/充电/空调/胎压)
    GET  /api/trips?vin=...&days=7              -> 近 N 天里程/能耗
    POST /api/control                          -> 下发控车命令 {vin, action, ...}

设计要点:
  * 账号 token / refresh token / 车端 token 全部落在 session.json(由 api_client 自己管理),
    进程内单例复用, 自动免短信续期(api_client 已实现)。
  * 会话互斥: 零跑单账号单会话。后端是唯一会话持有者, iOS 不直连云, 天然规避顶号。
  * 操作密码(PIN)加密方式默认 aes_jwt(实测唯一被服务端接受的方式), 见 const.py 注释。

启动:
    pip install -r requirements.txt
    python server.py
默认监听 0.0.0.0:8787。可用环境变量 ZERORUN_PORT / ZERORUN_HOST 覆盖。
"""
from __future__ import annotations

import os
import sys
import pathlib
import logging
import time
from dataclasses import asdict
from typing import Any

# ── 让上游 api_client 可被 import ──
# 默认去同级的 _upstream 目录(把 ha-leapmotor-cn 的 poller 放进来),
# 也可用环境变量 ZERORUN_UPSTREAM 指向任意包含 api_client.py 的目录。
_HERE = pathlib.Path(__file__).resolve().parent
_UP = os.environ.get("ZERORUN_UPSTREAM", str(_HERE / "_upstream"))
if _UP not in sys.path:
    sys.path.insert(0, _UP)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# 上游协议客户端(纯 Python)
try:
    from api_client import LeapmotorClient, Session, derive_hkdf_key, new_device_id  # type: ignore
except Exception as e:  # noqa: BLE001
    raise RuntimeError(
        f"无法导入上游 api_client.py。请把 ha-leapmotor-cn 的 poller/ 目录放到 "
        f"{_HERE / '_upstream'} 下, 或设置 ZERORUN_UPSTREAM 环境变量。原始错误: {e}"
    )

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("zerorun")

app = FastAPI(title="ZeroRunner Gateway", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # iOS 端直连; 如需收敛可改成具体网段
    allow_methods=["*"],
    allow_headers=["*"],
)

SESSION_FILE = _HERE / "session.json"
client: LeapmotorClient | None = None

# ── 验证码业务码 / 风控冷却 ─────────────────────────────────────────
# 上游实测: 1023=环境疑似高风险(冷却中), 36=发送频繁。
# 关键: 1023 后继续请求会**不断续期**冷却时间 —— 必须在本地挡住,
# 冷却期内直接返回提示, 绝不把请求发到上游。
RISK_COOLDOWN = 1023
SMS_TOO_OFTEN = 36
SMS_CODE_EXPIRED = 100116
COOLDOWN_SECONDS = 30 * 60          # 保守等 30 分钟(上游建议 >=30min)
FREQ_SECONDS = 65                   # 36 之后至少等 65s(上游限制 60s)
_risk_until = 0.0                   # 风控冷却截止 unix 时间
_freq_until = 0.0                   # 发送频繁截止 unix 时间
_last_sms_result: dict = {}         # 最近一次发码的原始响应(供诊断)


# ── 客户端单例: 加载/持久化 session ──────────────────────────────────
def get_client() -> LeapmotorClient:
    global client
    if client is not None:
        return client
    c = LeapmotorClient()
    if SESSION_FILE.exists():
        try:
            c.session = Session.load(SESSION_FILE)
            log.info("已载入已有会话: account=%s vin=%s",
                     c.session.account_id, c.session.car_vin)
        except Exception as e:  # noqa: BLE001
            log.warning("会话载入失败, 将重新登录: %s", e)
    client = c
    return c


def persist(c: LeapmotorClient) -> None:
    try:
        c.session.save(SESSION_FILE)
    except Exception as e:  # noqa: BLE001
        log.warning("会话保存失败: %s", e)


# ── 请求模型 ──────────────────────────────────────────────────────
class SendCodeReq(BaseModel):
    phone: str


class LoginReq(BaseModel):
    phone: str
    sms_code: str
    # 操作密码(PIN) 4 位数字; 敏感指令(锁/窗/空调/充电)需要。可空, 后续用 control 时再补。
    pwd: str = ""
    pwd_mode: str = "aes_jwt"


class ControlReq(BaseModel):
    vin: str
    action: str                 # 见 ACTIONS
    # 可选参数, 按 action 取
    value: Any = None           # 如 ac 温度、车窗档位 0/2/5/10、座椅档位 0~3
    operate_pwd: str = ""       # 若 session 未存 PIN, 可临时带上


# ── action -> 上游方法 映射 ─────────────────────────────────────────
# 上游 api_client 已封装好每条指令, 这里只做语义命名 + 参数适配。
ACTIONS = {
    "lock":          lambda c, vin, v, **k: c.lock(vin),
    "unlock":        lambda c, vin, v, **k: c.remote_control(vin, 110, {"value": "unlock"}),
    "find_car":      lambda c, vin, v, **k: c.find_car(vin),
    "trunk":         lambda c, vin, v, **k: c.trunk(vin, on=True),
    "trunk_close":   lambda c, vin, v, **k: c.trunk(vin, on=False),
    "window_open":   lambda c, vin, v, **k: c.windows_open(vin),
    "window_half":   lambda c, vin, v, **k: c.windows_half(vin),
    "window_vent":   lambda c, vin, v, **k: c.windows_vent(vin),
    "window_close":  lambda c, vin, v, **k: c.windows_close(vin),
    "sunshade":      lambda c, vin, v, **k: c.sunshade(vin, on=True),
    "sunshade_close":lambda c, vin, v, **k: c.sunshade(vin, on=False),
    "preheat_on":    lambda c, vin, v, **k: c.preheat_on(vin),
    "preheat_off":   lambda c, vin, v, **k: c.preheat_off(vin),
    "ac_on":         lambda c, vin, v, **k: c.ac_on(vin, temperature=float(v or 26)),
    "ac_off":        lambda c, vin, v, **k: c.ac_off(vin),
    "ac_quick":      lambda c, vin, v, **k: c.ac_quick(vin, mode=str(v or "boost_cool")),
    "mirror_heat":   lambda c, vin, v, **k: c.mirror_heat(vin, on=True),
    "seat_heat":     lambda c, vin, v, **k: c.set_seat(vin, position="driver", level=int(v or 2), heat=True),
    "seat_vent":     lambda c, vin, v, **k: c.set_seat(vin, position="driver", level=int(v or 2), heat=False),
    "steering_heat": lambda c, vin, v, **k: c.steering_heat(vin, on=True),
    "healthy_charge":lambda c, vin, v, **k: c.healthy_charging(vin, on=True),
}


# ── 接口 ──────────────────────────────────────────────────────────
@app.get("/api/health")
def health():
    c = get_client()
    return {"ok": True, "logged_in": bool(c.session.usable), "vin": c.session.car_vin}


def _wait_hint(until: float) -> str:
    left = max(1, int(until - time.time()))
    return f"还需等待约 {left // 60} 分 {left % 60} 秒"


@app.post("/api/send_code")
def send_code(req: SendCodeReq):
    global _risk_until, _freq_until, _last_sms_result
    now = time.time()

    # 本地冷却闸门: 绝不在冷却期内把请求发到上游(否则会不断续期风控)
    if now < _risk_until:
        raise HTTPException(429, f"账号处于风控冷却中(1023)，{_wait_hint(_risk_until)}。"
                                 "期间不要重复点击，否则冷却会延长。")
    if now < _freq_until:
        raise HTTPException(429, f"验证码发送过于频繁(36)，{_wait_hint(_freq_until)}再试。")

    c = get_client()
    try:
        # 上游 request_sms_code 内部用 RSA(base64url) 加密手机号再请求;
        # 手机号明文会被服务端报 1019 参数不能为空 → 收不到短信。
        resp = c.request_sms_code(req.phone)
    except Exception as e:
        raise HTTPException(502, f"发送验证码失败: {e}")

    if not isinstance(resp, dict):
        resp = {"code": None, "raw": str(resp)}
    _last_sms_result = dict(resp)
    bad = _code_of(resp)
    detail = str(resp.get("message") or resp.get("msg") or "")

    if bad == RISK_COOLDOWN:
        _risk_until = time.time() + COOLDOWN_SECONDS
        log.warning("触发风控 1023，本地冷却 %d 秒: %s", COOLDOWN_SECONDS, detail)
        raise HTTPException(429, f"账号环境疑似高风险(1023)：{detail}。"
                                 f"请静默等待 30 分钟后再试，期间重复请求会延长冷却。")
    if bad == SMS_TOO_OFTEN:
        _freq_until = time.time() + FREQ_SECONDS
        raise HTTPException(429, f"验证码发送过于频繁(36)：{detail}。请 {FREQ_SECONDS} 秒后再试。")
    if bad not in (None, 200, "200", 200.0):
        raise HTTPException(400, f"发送验证码失败({bad}): {detail}".rstrip())

    return {"ok": True, "code": bad, "msg": detail or "已发送"}


@app.get("/api/diag")
def diag():
    """诊断: 显示最近一次发码的真实上游响应与冷却状态(排障用)。"""
    now = time.time()
    return {
        "ok": True,
        "risk_cooldown_left": max(0, int(_risk_until - now)),
        "freq_cooldown_left": max(0, int(_freq_until - now)),
        "last_sms_result": _last_sms_result,
        "device_id": getattr(get_client().session, "device_id", ""),
    }


def _code_of(resp) -> Any:
    """从上游响应里取业务码; 取不到返回 None(交调用方判定)。"""
    if isinstance(resp, dict):
        c = resp.get("code")
        if c is None or isinstance(c, bool):
            return None
        return c
    return None


@app.post("/api/login")
def login(req: LoginReq):
    global _risk_until
    if time.time() < _risk_until:
        raise HTTPException(429, f"账号处于风控冷却中(1023)，{_wait_hint(_risk_until)}。"
                                 "期间不要重复尝试，否则冷却会延长。")
    c = get_client()
    # 上游 login: 手机号 + 验证码 -> 账号 token; 随后自动换车端 token
    try:
        resp = c.login(req.phone, req.sms_code)
    except Exception as e:
        raise HTTPException(401, f"登录失败: {e}")
    bad = _code_of(resp)
    detail = ""
    if isinstance(resp, dict):
        detail = str(resp.get("message") or resp.get("msg") or "")
    if bad == RISK_COOLDOWN:
        _risk_until = time.time() + COOLDOWN_SECONDS
        log.warning("登录触发风控 1023，本地冷却 %d 秒", COOLDOWN_SECONDS)
        raise HTTPException(429, f"账号环境疑似高风险(1023)：{detail}。"
                                 "请静默等待 30 分钟后再试，期间重复尝试会延长冷却。")
    if bad not in (None, 200, "200", 200.0):
        raise HTTPException(401, f"登录失败({bad}): {detail}".rstrip() or "登录失败")
    if not (getattr(c.session, "token", "") and getattr(c.session, "car_token", "")):
        raise HTTPException(401, "登录未返回有效凭证, 请检查验证码是否正确")
    if req.pwd:
        c.session.operate_pwd = req.pwd
        c.session.operate_pwd_mode = req.pwd_mode or "aes_jwt"
    # 选默认车 + 落地会话
    cars = c.get_vehicle_list()
    persist(c)
    log.info("登录成功, 车辆 %d 辆", len(cars))
    return {"ok": True, "vehicles": [asdict(v) for v in cars]}


@app.get("/api/vehicles")
def vehicles():
    c = get_client()
    if not c.session.usable:
        raise HTTPException(401, "未登录")
    cars = c.get_vehicle_list()
    return {"ok": True, "vehicles": [asdict(v) for v in cars]}


@app.get("/api/state")
def state(vin: str = ""):
    c = get_client()
    if not c.session.usable:
        raise HTTPException(401, "未登录")
    s = c.get_car_state(vin)
    return {"ok": True, "state": _serialize_state(s)}


@app.get("/api/trips")
def trips(vin: str = "", days: int = 7):
    c = get_client()
    if not c.session.usable:
        raise HTTPException(401, "未登录")
    data = c.get_mileage_range(vin, days=days)
    return {"ok": True, "trips": data}


@app.post("/api/control")
def control(req: ControlReq):
    c = get_client()
    if not c.session.usable:
        raise HTTPException(401, "未登录")
    fn = ACTIONS.get(req.action)
    if fn is None:
        raise HTTPException(400, f"未知 action: {req.action}")
    # 临时补 PIN
    if req.operate_pwd and not c.session.operate_pwd:
        c.session.operate_pwd = req.operate_pwd
    try:
        resp = fn(c, req.vin, req.value)
    except TypeError:
        # 个别方法签名不带 vent, 退化重试
        resp = fn(c, req.vin, req.value)
    persist(c)
    return {"ok": True, "resp": resp}


# ── helpers ────────────────────────────────────────────────────────


def _serialize_state(s) -> dict[str, Any]:
    """把 CarState 压成 iOS 好用的扁平 JSON。坐标统一输出 WGS-84(苹果地图口径)。"""
    def n(x):
        return None if x is None else round(float(x), 2)

    return {
        "vin": s.vin,
        "collect_time": s.collect_time,
        "soc": n(s.soc),                                   # 电量 %
        "range_km": n(s.range_km),                         # 剩余续航 km
        "lat": n(s.latitude_wgs),                          # WGS-84 纬度
        "lon": n(s.longitude_wgs),                         # WGS-84 经度
        "lat_gcj": n(s.latitude),                          # GCJ-02(高德/腾讯底图用)
        "lon_gcj": n(s.longitude),
        "locked": s.locked,                                # 车门锁
        "charging": s.charge_plugged,                      # 插枪
        "windows_open": s.windows_open,                    # 车窗
        "sunshade_open": s.sunshade_open,                  # 遮阳帘
        "tire_bar": {
            "fl": n(s.tire_bar("fl")), "fr": n(s.tire_bar("fr")),
            "rl": n(s.tire_bar("rl")), "rr": n(s.tire_bar("rr")),
        },
        "ac_on": s.flag("ac_switch") if s.get("ac_switch") is not None else None,
        "cabin_temp": n(s.get("cabin_temp")),
        "speed": n(s.get("vehicle_speed")),
        "gear": s.get("gear"),
        "raw": s.signals,                                  # 全量信号(留作扩展)
    }


if __name__ == "__main__":
    import uvicorn
    host = os.environ.get("ZERORUN_HOST", "0.0.0.0")
    port = int(os.environ.get("ZERORUN_PORT", "8787"))
    log.info("ZeroRunner 网关启动 %s:%d  (upstream=%s)", host, port, _UP)
    uvicorn.run(app, host=host, port=port)
