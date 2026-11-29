import Foundation
import Combine

// MARK: - 统一 API 客户端
// 与 Python 后端网关 (server.py) 通信。所有页面只跟 ApiClient 打交道,
// 不直接拼 URL —— 换后端地址只改 baseURL 一处。
@MainActor
final class ApiClient: ObservableObject {
    static let shared = ApiClient()

    // ⚠️ 部署后端后, 把这里改成你的网关地址, 例如:
    //     http://192.168.1.10:8787   (局域网)
    //     https://api.你的域名       (公网, 需 HTTPS + 证书)
    // 用 #define 方便在 Info.plist 里按 build configuration 覆盖。
    private(set) var baseURL: URL

    @Published var vehicles: [Vehicle] = []
    @Published var selectedVIN: String = ""
    @Published var isLoggedIn: Bool = false

    // 简单会话缓存: token 存 Keychain/UserDefaults(这里用 UserDefaults 简化)
    private let tokenKey = "zerorun.token"

    init() {
        let raw = Bundle.main.object(forInfoDictionaryKey: "ZRServerURL") as? String
            ?? "http://192.168.1.10:8787"
        self.baseURL = URL(string: raw)!
    }

    // 允许「我的」页在运行时切换服务器地址
    func setBaseURL(_ raw: String) {
        guard let u = URL(string: raw.trimmingCharacters(in: .whitespacesAndNewlines)),
              u.scheme == "http" || u.scheme == "https" else { return }
        self.baseURL = u
    }

    var token: String? {
        get { UserDefaults.standard.string(forKey: tokenKey) }
        set {
            if let v = newValue { UserDefaults.standard.set(v, forKey: tokenKey) }
            else { UserDefaults.standard.removeObject(forKey: tokenKey) }
        }
    }

    // MARK: - 底层请求
    private func request<T: Decodable>(_ path: String,
                                       method: String = "GET",
                                       body: [String: Any]? = nil,
                                       as type: T.Type) async throws -> T {
        var url = baseURL.appendingPathComponent(path)
        var req = URLRequest(url: url)
        req.httpMethod = method
        req.timeoutInterval = 15
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token { req.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization") }
        if let body { req.httpBody = try JSONSerialization.data(withJSONObject: body) }

        let data: Data
        let resp: URLResponse
        do {
            (data, resp) = try await URLSession.shared.data(for: req)
        } catch let e as URLError {
            throw APIError.network(APIError.zhNetwork(e, baseURL: baseURL))
        } catch {
            throw APIError.network("网络请求失败：\(error)")
        }
        guard let http = resp as? HTTPURLResponse else {
            throw APIError.server("服务器响应异常")
        }
        if http.statusCode == 401 {
            throw APIError.unauthorized
        }
        if http.statusCode == 429 {
            // 风控/频率冷却: 后端已挡住, 直接展示可读提示(去掉 FastAPI 的 JSON 外壳)
            let raw = String(data: data, encoding: .utf8) ?? "请求过于频繁"
            throw APIError.cooldown(APIError.friendlyMessage(raw))
        }
        guard (200..<300).contains(http.statusCode) else {
            let msg = String(data: data, encoding: .utf8) ?? "HTTP \(http.statusCode)"
            throw APIError.server(APIError.friendlyMessage(msg))
        }
        return try JSONDecoder().decode(T.self, from: data)
    }

    // MARK: - 健康检查 / 登录 / 诊断
    func health() async throws -> HealthResp {
        try await request("api/health", as: HealthResp.self)
    }

    // 读取后端诊断状态: 上次发码的真实上游返回 + 风控冷却剩余秒数
    func diag() async throws -> [String: AnyCodable] {
        try await request("api/diag", as: [String: AnyCodable].self)
    }

    func sendCode(phone: String) async throws -> SimpleResp {
        try await request("api/send_code", method: "POST", body: ["phone": phone], as: SimpleResp.self)
    }

    func login(phone: String, smsCode: String, pwd: String = "") async throws -> LoginResp {
        let r = try await request("api/login", method: "POST",
                                 body: ["phone": phone, "sms_code": smsCode, "pwd": pwd],
                                 as: LoginResp.self)
        self.vehicles = r.vehicles
        self.isLoggedIn = true
        return r
    }

    // MARK: - 数据
    func fetchVehicles() async throws -> [Vehicle] {
        struct R: Decodable { let vehicles: [Vehicle] }
        let r = try await request("api/vehicles", as: R.self)
        self.vehicles = r.vehicles
        if selectedVIN.isEmpty { selectedVIN = r.vehicles.first?.vin ?? "" }
        return r.vehicles
    }

    func fetchState(vin: String) async throws -> CarState {
        struct R: Decodable { let state: CarState }
        let r = try await request("api/state?vin=\(vin)", as: R.self)
        return r.state
    }

    func control(vin: String, action: String, value: Any? = nil) async throws -> SimpleResp {
        var body: [String: Any] = ["vin": vin, "action": action]
        if let value { body["value"] = value }
        return try await request("api/control", method: "POST", body: body, as: SimpleResp.self)
    }
}

// MARK: - 响应模型
struct HealthResp: Codable { let ok: Bool; let loggedIn: Bool; let vin: String
    enum CodingKeys: String, CodingKey { case ok; case loggedIn; case vin } }

struct SimpleResp: Codable { let ok: Bool }

struct LoginResp: Codable {
    let ok: Bool
    let vehicles: [Vehicle]
    enum CodingKeys: String, CodingKey { case ok; case vehicles }
}

// MARK: - 错误
enum APIError: LocalizedError {
    case unauthorized
    case cooldown(String)
    case network(String)
    case server(String)

    var errorDescription: String? {
        switch self {
        case .unauthorized: return "登录已失效，请重新登录"
        case .cooldown(let m): return m
        case .network(let m): return m
        case .server(let m): return "服务异常：\(m)"
        }
    }
}

// 后端 FastAPI 错误体形如 {"detail":"..."}; 抽出来给 UI 看, 避免显示一坨 JSON。
extension APIError {
    static func friendlyMessage(_ raw: String) -> String {
        if let d = raw.data(using: .utf8),
           let obj = try? JSONSerialization.jsonObject(with: d) as? [String: Any],
           let detail = obj["detail"] as? String {
            return detail
        }
        return raw
    }

    // 把 iOS 系统 URLError 的英文文案全部换成中文, 并带上排查指引。
    static func zhNetwork(_ e: URLError, baseURL: URL) -> String {
        let host = baseURL.host ?? "服务器"
        switch e.code {
        case .timedOut:
            return "连接服务器超时（15 秒）。请确认：①后端已启动；②「我的 → 服务器」地址正确；③手机和电脑在同一 WiFi。"
        case .cannotConnectToHost:
            return "连不上服务器 \(host)。请确认后端已启动、IP 和端口（8787）正确，电脑防火墙已放行。"
        case .notConnectedToInternet:
            return "手机没有网络，请检查 WiFi 或蜂窝数据。"
        case .cannotFindHost:
            return "找不到服务器 \(host)，请检查地址是否写错。"
        case .networkConnectionLost:
            return "网络连接中断，请重试。"
        case .dnsLookupFailed:
            return "域名解析失败，请检查服务器地址。"
        case .secureConnectionFailed, .serverCertificateUntrusted:
            return "服务器证书不受信任，请检查 HTTPS 配置或改用局域网 HTTP 地址。"
        case .badServerResponse:
            return "服务器返回的数据异常，请确认后端版本正确。"
        case .httpTooManyRedirects:
            return "服务器重定向次数过多，请检查地址。"
        case .resourceUnavailable:
            return "服务器资源不可用，请稍后重试。"
        case .dataNotAllowed:
            return "当前不允许使用移动数据，请开启 WiFi 或允许蜂窝数据。"
        default:
            return "网络请求失败（错误码 \(e.errorCode)）：\(e.errorDescription ?? "未知错误")"
        }
    }
}

// 所有 View / Store 统一用 zh 取中文文案, 杜绝英文 localizedDescription  leakage。
extension Error {
    var zh: String { (self as? APIError)?.errorDescription ?? localizedDescription }
}
