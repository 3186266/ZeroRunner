import Foundation
import Combine

// MARK: - 全局车辆状态仓库
// 持有当前车辆、最近一帧车况、登录态, 并做定时轮询(行驶中 6s, 停车 60s)。
// 所有子页面从 store 读数据, 控车动作也走 store, 保证单一数据源。
@MainActor
final class CarStore: ObservableObject {
    @Published var state: CarState?
    @Published var isLoading: Bool = false
    @Published var lastError: String?
    @Published var isLoggedIn: Bool = false

    private var pollTask: Task<Void, Never>?
    private let api = ApiClient.shared

    // MARK: 登录
    func login(phone: String, code: String, pwd: String = "") async {
        isLoading = true; defer { isLoading = false }
        do {
            _ = try await api.login(phone: phone, smsCode: code, pwd: pwd)
            isLoggedIn = true
            await refreshVehicles()
            startPolling()
        } catch {
            lastError = error.zh
        }
    }

    func refreshVehicles() async {
        do { _ = try await api.fetchVehicles() }
        catch { lastError = error.zh }
    }

    // MARK: 轮询
    func startPolling() {
        pollTask?.cancel()
        pollTask = Task { [weak self] in
            while !Task.isCancelled {
                await self?.tick()
                let interval = self?.state?.speed ?? 0 > 1 ? 6 : 60
                try? await Task.sleep(nanoseconds: UInt64(interval) * 1_000_000_000)
            }
        }
    }

    func stopPolling() { pollTask?.cancel() }

    private func tick() async {
        let vin = api.selectedVIN
        guard !vin.isEmpty else { return }
        do {
            let s = try await api.fetchState(vin: vin)
            self.state = s
            self.lastError = nil
        } catch {
            self.lastError = error.zh
        }
    }

    // MARK: 控车(带轻提示)
    @discardableResult
    func control(_ action: String, value: Any? = nil) async -> Bool {
        let vin = api.selectedVIN
        guard !vin.isEmpty else { return false }
        do {
            _ = try await api.control(vin: vin, action: action, value: value)
            // 控车后立即刷新一帧, 让 UI 反馈更快
            await tick()
            return true
        } catch {
            lastError = error.zh
            return false
        }
    }

    func refreshNow() async { await tick() }
}
