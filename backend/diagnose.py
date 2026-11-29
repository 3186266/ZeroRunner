#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""零跑控车 —— 收不到验证码 一键诊断。

用法:
    python diagnose.py 13800138000      # 用你自己的手机号(务必是子账号)

会依次检查:
  1. 上游协议客户端能否正常导入
  2. 本机网络能否到达零跑账号服务
  3. 用 RSA 加密手机号请求验证码, 打印零跑云的真实返回码和 msg
  4. 给出针对性建议(1023 风控 / 36 频繁 / 1019 参数 / 500 服务端)

⚠️  只请求一次! 1023 之后反复请求会不断延长冷却时间。
"""
from __future__ import annotations

import sys
import pathlib

_HERE = pathlib.Path(__file__).resolve().parent
if str(_HERE / "_upstream") not in sys.path:
    sys.path.insert(0, str(_HERE / "_upstream"))

RISK_COOLDOWN = 1023
SMS_TOO_OFTEN = 36

ADVICE = {
    RISK_COOLDOWN: "账号环境被风控。请静默等待 30 分钟以上, 期间不要调用任何接口, "
                   "之后只试一次。反复请求会不断续期冷却(曾把 10 分钟拖成数小时)。",
    SMS_TOO_OFTEN: "验证码发送过于频繁, 等 1 分钟后再试。",
    1019: "参数错误。检查手机号是否为 11 位、是否为子账号手机号。",
    500: "零跑服务端内部错误。可能是号码无效或服务端临时故障, 稍后再试。",
}


def main() -> int:
    if len(sys.argv) < 2:
        print("用法: python diagnose.py <手机号>\n例: python diagnose.py 13800138000")
        return 2
    phone = sys.argv[1].strip()
    if not (phone.isdigit() and len(phone) == 11):
        print(f"手机号格式不对: {phone!r} (应为 11 位数字)")
        return 2

    print("=" * 60)
    print("零跑验证码诊断")
    print("=" * 60)
    print(f"手机号: {phone[:3]}****{phone[-4:]}")
    print()

    try:
        from api_client import LeapmotorClient
    except Exception as e:
        print(f"[失败] 无法导入上游协议客户端: {e}")
        print(f"请确认 {_HERE / '_upstream' / 'api_client.py'} 存在")
        return 1
    print("[OK] 协议客户端已加载")

    c = LeapmotorClient()
    print(f"     device_id = {c.session.device_id}")

    print("\n正在向零跑云请求验证码 (只此一次) ...")
    try:
        resp = c.request_sms_code(phone)
    except Exception as e:
        print(f"[失败] 网络请求异常: {type(e).__name__}: {e}")
        print("检查: 本机能否上网、是否被代理/防火墙拦截 appuser.leapmotor.cn")
        return 1

    if not isinstance(resp, dict):
        print(f"[失败] 返回格式异常: {resp}")
        return 1

    code = resp.get("code")
    msg = resp.get("msg") or resp.get("message") or ""
    print(f"\n零跑云返回: code={code} msg={msg}")
    print(f"完整响应: {resp}")

    if code == 200:
        print("\n[OK] 验证码已发送, 请查看手机短信(含骚扰拦截箱)。")
        return 0
    if code in ADVICE:
        print(f"\n[诊断] {ADVICE[code]}")
    else:
        print("\n[诊断] 未知返回码, 请把上面的完整响应发给开发者。")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
