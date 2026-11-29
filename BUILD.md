# 零跑控车 iOS · 无 Mac 云端编译指南

## 前提（10 分钟，只需浏览器）

### 1. 注册 Apple Developer（免费/付费均可签名）

1. 打开 https://developer.apple.com/account → 用 Apple ID 登录
2. 进入 **Certificates, Identifiers & Profiles**
3. 左侧 **Keys** → **+** 新建一个 App Store Connect API Key：
   - Name：`ZeroRunner CI`
   - Access：**Developer** 即可（不需要 Admin）
   - 创建后立即下载 `.p8` 文件（**只下载一次，关闭后无法再下载**）
4. 记下两个值：**Key ID**（10 位字母数字）和 **Issuer ID**（UUID）

### 2. 获取 Team ID

同一个页面左侧 **Membership** → 看 **Team ID**（10 位字母数字）。

### 3. 把工程上传到 GitHub

```bash
# 本地 git 推送（或直接拖到 GitHub 网页新建仓库）
git init
git add .
git commit -m "ZeroRunner iOS app"
git remote add origin https://github.com/你的用户名/ZeroRunner.git
git push -u origin main
```

### 4. 设置 GitHub Secrets

进入仓库 → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**，创建 4 个：

| Secret 名 | 值 | 来源 |
|---|---|---|
| `APP_STORE_CONNECT_API_KEY_ID` | 10 位 Key ID | 步骤 1 |
| `APP_STORE_CONNECT_API_ISSUER_ID` | Issuer ID UUID | 步骤 1 |
| `APP_STORE_CONNECT_API_KEY_CONTENT` | `.p8 文件**完整内容**（BEGIN 到 END） | 步骤 1 下载的 .p8 |
| `TEAM_ID` | 10 位 Team ID | 步骤 2 |

### 5. 触发编译

进入仓库 → **Actions** → 左侧选 **Build ZeroRunner IPA** → 右侧 **Run workflow**：
- Team ID：填你的 Team ID
- Bundle ID：默认 `com.zerorun.app`（不需要改）
- 点 **Run workflow**

等待约 5–10 分钟，编译完成后：
- **Artifacts** 区域会出现 `ZeroRunner-iPA` → 点击下载 `.ipa`

## 装包到手机（Windows 即可）

### 方法 A：Sideloadly（推荐，无需 Apple ID）

1. Windows 下载 Sideloadly：https://sideloadly.io
2. iPhone 用数据线连电脑，信任电脑
3. Sideloadly 选择下载的 `.ipa`，输入任意 Apple ID（不需要付费开发者），点击 **Start**
4. 手机设置 → 通用 → VPN与设备管理 → 信任证书
5. 图标出现在桌面

> 免费 Apple ID 签名的 App 每 7 天会过期，重新 sideload 一次即可。

### 方法 B：fir.im / 蒲公英（推荐给朋友测试）

上传 `.ipa` 到 https://www.pgyer.com 或 https://www.betaqr.com，生成二维码，手机扫码直接安装。

## 后端部署

```bash
cd zerorun/backend
pip install -r requirements.txt
python server.py          # 默认 0.0.0.0:8787
```

- 局域网：iOS 设置「我的→服务器」填 `http://<电脑局域网IP>:8787`
- 公网：套一层 Nginx/Caddy + HTTPS（ATS 要求）
- 用**子账号**接入零跑，避免顶掉官方 App

## 收不到短信验证码?

按下面顺序排查:

1. **确认后端已启动**:浏览器打开 `http://<电脑IP>:8787/api/health`,应返回 `{"ok":true,...}`。
   App 里「我的→服务器」必须与这个地址一致。地址不对 = 根本连不上后端。
2. **确认用的是子账号手机号**:零跑主账号登录会把你手机上的官方 App 顶下线,
   且可能触发风控。子账号 = 另一个手机号注册,主账号在「车辆共享」里授权给它。
3. **看真实返回码**:App「我的→登录诊断→检查后端与验证码状态」,
   或浏览器打开 `/api/diag`,会显示上次发码零跑云返回的 `code` 和 `msg`:
   - `code=1023` 环境疑似高风险 → **静默等 30 分钟**,期间不要点发码,
     否则冷却时间会被不断续期(本版后端已在本地拦截,冷却期内不会再把请求发上去)。
   - `code=36` 发送频繁 → 等 1 分钟。
   - `code=1019` 参数错误 → 手机号格式检查(必须 11 位)。
   - `code=500` → 零跑服务端临时故障或号码无效,稍后重试。
4. **短信被拦截**:检查手机短信拦截/骚扰拦截记录。

协议说明:发码接口 `phoneNo` 参数必须是 **RSA(base64url) 加密后的手机号**,
明文会被零跑报 `1019 参数不能为空`。本项目已按此实现,与上游 ha-leapmotor-cn v0.3.9 一致。

## 如果编译报错

| 错误 | 原因 | 解决 |
|---|---|---|
| `No signing certificate` | Team ID 未配对 `.p8` | 检查 Secrets 三个值是否完整 |
| `Provisioning profile doesn't include...` | Bundle ID 未注册 | 开发者后台 Identifiers 里加 `com.zerorun.app` |
| `xcodebuild: error: Unable to find...` | scheme 名称不匹配 | 确认 scheme 叫 `ZeroRunner` |
| 编译超时 | 网络波动 | 重跑 workflow（免费额度每天足够） |
