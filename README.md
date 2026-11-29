# ZeroRunner —— 零跑第三方控车 iOS 应用

> 第三方开源项目，非零跑官方产品，与零跑无任何隶属/合作关系。请仅在你**本人拥有或获得车主明确授权**的车辆上使用远程控制功能，风险自负。

## 功能清单

| 模块 | 功能 |
|---|---|
| 首页 | 车辆概览、电量/续航、车门锁（一键上锁/解锁）、胎压/车窗/遮阳帘/空调状态、下拉刷新 |
| 控车 | 车门锁、后备箱、空调（温度调节+开关+极速制冷+除雾）、车窗四档、座椅加热/通风、方向盘/后视镜加热、健康充电、电池预热、寻车鸣笛、遮阳帘 |
| 定位 | Apple 地图实时位置、车速、续航，坐标为 WGS-84（苹果地图口径） |
| 行程 | 近 7/30 天里程、耗电、百公里能耗，逐日明细 + 自绘折线图 |
| 我的 | 多车切换、服务器地址设置、退出登录 |

底栏 5 大分类：首页 / 控车 / 定位 / 行程 / 我的。深色玻璃拟态 + 零跑品牌绿 UI。

## 架构

```
ZeroRunner (iOS, SwiftUI)
    │  HTTP/JSON
    ▼
backend/server.py  (Python FastAPI 网关)
    │  import
    ▼
backend/_upstream/api_client.py  (来自 ha-leapmotor-cn 的零跑中国云协议, 纯 Python)
    │  HTTPS
    ▼
零跑云端 (appgateway.leapmotor.com 等)
```

iOS **不直连云**，只跟你的网关通信 —— 这样会话/签名/续期全部集中在后端，规避零跑"单账号单会话"的互相顶号问题。

## 部署后端

```bash
cd zerorun/backend
pip install -r requirements.txt
python server.py          # 默认 0.0.0.0:8787
```

- 首次运行会在 `backend/` 下生成 `session.json`（会话缓存）。
- 接口：`GET /api/health`、`POST /api/send_code`、`POST /api/login`、
  `GET /api/vehicles`、`GET /api/state`、`GET /api/trips`、`POST /api/control`。
- 局域网用：iOS 端「我的 → 服务器」填 `http://<电脑局域网IP>:8787`。
- 公网用：套一层 Nginx/Caddy + HTTPS（必须 HTTPS，ATS 要求）。
- 环境变量：`ZERORUN_HOST` / `ZERORUN_PORT` / `ZERORUN_UPSTREAM`（自定义协议源码路径）。

## 编译 iOS（必须在 Mac 上做）

`.ipa` 只能在 **macOS + Xcode** 上签名打包。当前 Windows 环境已生成完整可编译工程：

1. 把整个 `zerorun/ios/` 目录拷到 Mac。
2. 双击 `ZeroRunner.xcodeproj` 打开。
3. 模拟器直接点 ▶ 运行（无需签名）验证 UI。
4. 出 `.ipa`：
   - Xcode → Signing & Capabilities → 选你的 Apple ID Team，会自动生成 `iOS Development` 描述文件；
   - Product → Archive → Distribute App → Ad Hoc / Development → Export 得到 `.ipa`；
   - 真机调试需设备 UDID 加入描述文件。
5. 服务器地址：构建前改 `ZeroRunner/Info.plist` 的 `ZRServerURL`，或在 App 内「我的 → 服务器」改。

> 工程信息：iOS 16+，SwiftUI，无第三方依赖（地图用系统 MapKit，图表自绘），
> bundle id `com.zerorun.app`，deployment target 16.0。

## 协议来源

- 后端协议复用 [MiRaToo/ha-leapmotor-cn](https://github.com/MiRaToo/ha-leapmotor-cn)
  （零跑中国云，C10/T03 等真车实证，AGPL-3.0，已附 LICENSE）。
- 上游客户端 `poller/api_client.py` 纯 Python、不依赖 Home Assistant，已放入 `backend/_upstream/`。
- 控车指令码、坐标换算、操作密码加密方式均来自该项目 `docs/PROTOCOL.md`。

## 已知限制

- 零跑单账号单会话：建议用子账号接入，避免顶掉官方 App 登录。
- 操作密码（PIN）加密方式默认 `aes_jwt`（实测唯一被服务端接受的方式）。
- 接口随时可能被云端调整而失效，属逆向项目固有风险。
