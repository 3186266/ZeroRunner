import SwiftUI

// 根视图: 未登录 -> 登录页; 已登录 -> 主 TabView。
struct RootView: View {
    @EnvironmentObject var api: ApiClient

    var body: some View {
        Group {
            if api.isLoggedIn {
                MainTabView()
            } else {
                LoginView()
            }
        }
    }
}

// MARK: - 主底栏(清晰分类)
// 5 个分类: 首页 / 控车 / 定位 / 行程能耗 / 我的
struct MainTabView: View {
    @EnvironmentObject var api: ApiClient
    @EnvironmentObject var store: CarStore

    var body: some View {
        TabView {
            // ① 首页 —— 车辆概览 + 电池
            HomeView()
                .tabItem { Label("首页", systemImage: "house.fill") }

            // ② 控车 —— 门锁/空调/车窗/座椅/充电/寻车
            ControlView()
                .tabItem { Label("控车", systemImage: "car.fill") }

            // ③ 定位 —— 地图 + 当前位置
            LocationView()
                .tabItem { Label("定位", systemImage: "location.fill") }

            // ④ 行程能耗 —— 轨迹 + 里程/耗电
            TripsView()
                .tabItem { Label("行程", systemImage: "map.fill") }

            // ⑤ 我的 —— 车辆切换 / 设置
            ProfileView()
                .tabItem { Label("我的", systemImage: "person.fill") }
        }
        .tint(Color.lrGreen)
    }
}
