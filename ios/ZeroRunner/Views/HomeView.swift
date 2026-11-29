import SwiftUI

// 首页: 车辆大图 + 电池/续航核心信息 + 快速状态。数据来自 store。
struct HomeView: View {
    @EnvironmentObject var api: ApiClient
    @EnvironmentObject var store: CarStore
    @State private var refreshing = false

    var body: some View {
        ZStack {
            AppBackground()
            ScrollView(showsIndicators: false) {
                VStack(spacing: 18) {
                    header
                        .padding(.top, 8)
                    carHero
                    batteryCard
                    quickStats
                    lockCard
                }
                .padding(.horizontal, 20)
                .padding(.bottom, 30)
            }
            .refreshable { await refresh() }
        }
    }

    // MARK: 顶部标题栏
    private var header: some View {
        HStack {
            VStack(alignment: .leading, spacing: 4) {
                Text(currentVehicle?.displayName ?? "零跑").font(.lrTitle).foregroundColor(.lrText)
                Text(subtitle).font(.lrCaption).foregroundColor(.lrTextSub)
            }
            Spacer()
            Button { Task { await refresh() } } label: {
                Image(systemName: "arrow.clockwise")
                    .font(.system(size: 16, weight: .semibold))
                    .foregroundColor(.lrTextSub)
                    .padding(12)
                    .background(Color.lrCard)
                    .clipShape(Circle())
            }
        }
    }

    private var subtitle: String {
        guard let s = store.state else { return "正在连接…" }
        if let sp = s.speed, sp > 1 { return "行驶中 · \(Int(sp)) km/h" }
        if s.collectTime > 0 { return "更新于 \(RelativeTimeFormatter.string(from: s.collectTime))" }
        return "在线"
    }

    private var currentVehicle: Vehicle? {
        api.vehicles.first { $0.vin == api.selectedVIN }
    }

    // MARK: 车辆大图卡
    private var carHero: some View {
        GlassCard(padding: 24) {
            VStack(spacing: 18) {
                ZStack {
                    // 光晕
                    Circle()
                        .fill(chargeGlow)
                        .frame(width: 180, height: 180)
                        .blur(radius: 30)
                    Image(systemName: carIcon)
                        .resizable()
                        .scaledToFit()
                        .frame(height: 110)
                        .foregroundColor(.lrText)
                }
                .padding(.top, 8)
                HStack {
                    Label(socText, systemImage: "battery.100batteryblock")
                        .font(.lrNum(20)).foregroundColor(.lrText)
                    Spacer()
                    Label(rangeText, systemImage: "location.north.line.fill")
                        .font(.lrNum(20)).foregroundColor(.lrGreen)
                }
            }
        }
    }

    private var carIcon: String {
        if let g = store.state?.gear, g > 0 { return "car.side.fill" }
        return store.state?.locked == true ? "car.fill" : "door.left.hand.open"
    }

    private var chargeGlow: Color {
        if store.state?.charging == true { return Color.lrBlue.opacity(0.5) }
        let soc = store.state?.soc ?? 0
        if soc < 20 { return Color.lrRed.opacity(0.4) }
        return Color.lrGreen.opacity(0.45)
    }

    private var socText: String {
        guard let s = store.state?.soc else { return "-- %" }
        return String(format: "%.0f%%", s)
    }
    private var rangeText: String {
        guard let r = store.state?.rangeKm else { return "-- km" }
        return String(format: "%.0f km", r)
    }

    // MARK: 电池大卡
    private var batteryCard: some View {
        GlassCard {
            VStack(alignment: .leading, spacing: 14) {
                HStack {
                    Text("电池").font(.lrHead).foregroundColor(.lrText)
                    Spacer()
                    Text(batteryHealth).font(.lrCaption).foregroundColor(.lrTextSub)
                }
                // 电量条
                GeometryReader { geo in
                    ZStack(alignment: .leading) {
                        Capsule().fill(Color.white.opacity(0.08)).frame(height: 14)
                        Capsule()
                            .fill(LinearGradient(colors: socColors, startPoint: .leading, endPoint: .trailing))
                            .frame(width: max(6, geo.size.width * socRatio), height: 14)
                    }
                }
                .frame(height: 14)
                HStack {
                    Label("续航 \(rangeText)", systemImage: "road.lanes")
                    Spacer()
                    Label(cabinText, systemImage: "thermometer.medium")
                }
                .font(.lrCaption).foregroundColor(.lrTextSub)
            }
        }
    }

    private var batteryHealth: String {
        if store.state?.charging == true { return "充电中" }
        let soc = store.state?.soc ?? 0
        return soc < 20 ? "电量偏低" : "状态良好"
    }

    private var socRatio: CGFloat {
        let soc = store.state?.soc ?? 0
        return CGFloat(min(max(soc, 0), 100) / 100)
    }
    private var socColors: [Color] {
        let soc = store.state?.soc ?? 0
        if soc < 20 { return [.lrRed, .lrOrange] }
        if soc < 50 { return [.lrOrange, .lrGreen] }
        return [.lrGreen, Color(red: 0.3, green: 0.95, blue: 0.55)]
    }
    private var cabinText: String {
        guard let t = store.state?.cabinTemp else { return "车内 --°C" }
        return String(format: "车内 %.0f°C", t)
    }

    // MARK: 快速状态四宫格
    private var quickStats: some View {
        HStack(spacing: 12) {
            StatTile(title: "胎压", value: tireText, icon: "circle.dotted", color: .lrBlue)
            StatTile(title: "车窗", value: windowText, icon: "rectangle.dashed", color: .lrOrange)
            StatTile(title: "遮阳帘", value: sunroofText, icon: "sun.max", color: .lrOrange)
            StatTile(title: "空调", value: acText, icon: "snowflake", color: .lrBlue)
        }
    }

    private var tireText: String {
        guard let t = store.state?.tireBar, let v = t.fl else { return "--" }
        return String(format: "%.1f", v)
    }
    private var windowText: String { store.state?.windowsOpen == true ? "开" : "关" }
    private var sunroofText: String { store.state?.sunshadeOpen == true ? "开" : "关" }
    private var acText: String { store.state?.acOn == true ? "开" : "关" }

    // MARK: 门锁卡
    private var lockCard: some View {
        GlassCard {
            HStack(spacing: 16) {
                ZStack {
                    Circle().fill(Color.lrGreen.opacity(0.15)).frame(width: 54, height: 54)
                    Image(systemName: store.state?.locked == true ? "lock.fill" : "lock.open.fill")
                        .font(.system(size: 22)).foregroundColor(.lrGreen)
                }
                VStack(alignment: .leading, spacing: 4) {
                    Text(store.state?.locked == true ? "已上锁" : "未上锁").font(.lrHead).foregroundColor(.lrText)
                    Text(store.state?.locked == true ? "车辆安全" : "请及时上锁").font(.lrCaption).foregroundColor(.lrTextSub)
                }
                Spacer()
                Button {
                    Task { await store.control(store.state?.locked == true ? "unlock" : "lock") }
                } label: {
                    Text(store.state?.locked == true ? "解锁" : "上锁")
                        .font(.lrBody).foregroundColor(.black)
                        .padding(.horizontal, 22).padding(.vertical, 12)
                        .background(Color.lrGreen).clipShape(Capsule())
                }
            }
        }
    }

    private func refresh() async {
        await store.refreshNow()
    }
}

// MARK: 状态小方块
struct StatTile: View {
    let title: String
    let value: String
    let icon: String
    let color: Color
    var body: some View {
        GlassCard(padding: 12) {
            VStack(alignment: .leading, spacing: 10) {
                Image(systemName: icon).font(.system(size: 16)).foregroundColor(color)
                Text(value).font(.lrNum(16)).foregroundColor(.lrText)
                Text(title).font(.lrCaption).foregroundColor(.lrTextSub)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}

// MARK: 相对时间
enum RelativeTimeFormatter {
    static func string(from epochMs: Int64) -> String {
        let date = Date(timeIntervalSince1970: Double(epochMs) / 1000)
        let f = RelativeDateTimeFormatter()
        f.unitsStyle = .abbreviated
        return f.localizedString(for: date, relativeTo: Date())
    }
}
