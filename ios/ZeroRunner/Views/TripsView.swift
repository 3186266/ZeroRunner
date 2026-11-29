import SwiftUI

// 行程能耗页: 近 7 天里程 / 耗电 / 百公里能耗折线 + 当日数据卡。
// 后端 /api/trips 返回原始结构(字段随车/版本浮动), 这里做容错解析 + 占位。
struct TripsView: View {
    @EnvironmentObject var store: CarStore
    @State private var days: Int = 7
    @State private var tripData: [[String: AnyCodable]] = []
    @State private var summary: [String: AnyCodable] = [:]
    @State private var loading = false

    var body: some View {
        ZStack {
            AppBackground()
            ScrollView(showsIndicators: false) {
                VStack(spacing: 18) {
                    HStack {
                        Text("行程能耗").font(.lrTitle).foregroundColor(.lrText)
                        Spacer()
                        Picker("", selection: $days) {
                            Text("7天").tag(7)
                            Text("30天").tag(30)
                        }
                        .pickerStyle(.segmented)
                        .frame(width: 120)
                    }
                    .padding(.top, 8)

                    if loading {
                        ProgressView().padding(.top, 40)
                    } else if tripData.isEmpty {
                        emptyState
                    } else {
                        summaryCards
                        chartCard
                        dailyList
                    }
                }
                .padding(.horizontal, 20)
                .padding(.bottom, 30)
            }
        }
        .task { await load() }
        .onChange(of: days) { _, _ in Task { await load() } }
    }

    // MARK: 汇总卡
    private var summaryCards: some View {
        HStack(spacing: 12) {
            TripStat(title: "总里程", value: totalKm, unit: "km", color: .lrBlue)
            TripStat(title: "总耗电", value: totalKwh, unit: "kWh", color: .lrOrange)
            TripStat(title: "平均能耗", value: avgEff, unit: "kWh/100km", color: .lrGreen)
        }
    }

    // MARK: 折线
    private var chartCard: some View {
        GlassCard {
            VStack(alignment: .leading, spacing: 12) {
                Text("近 \(days) 天里程").font(.lrHead).foregroundColor(.lrText)
                MileageChart(data: dailyKm)
                    .frame(height: 160)
            }
        }
    }

    // MARK: 逐日列表
    private var dailyList: some View {
        GlassCard {
            VStack(alignment: .leading, spacing: 10) {
                Text("逐日明细").font(.lrHead).foregroundColor(.lrText)
                ForEach(Array(dailyRows.enumerated()), id: \.offset) { _, row in
                    HStack {
                        Text(row.day).font(.lrBody).foregroundColor(.lrText)
                        Spacer()
                        Text(String(format: "%.1f km", row.km)).font(.lrBody).foregroundColor(.lrTextSub)
                    }
                    .padding(.vertical, 4)
                    if row.day != dailyRows.last?.day { Divider().opacity(0.1) }
                }
            }
        }
    }

    private var emptyState: some View {
        GlassCard {
            VStack(spacing: 12) {
                Image(systemName: "map").font(.system(size: 40)).foregroundColor(.lrTextFaint)
                Text("暂无行程数据").font(.lrHead).foregroundColor(.lrTextSub)
                Text("行驶后自动记录轨迹与能耗").font(.lrCaption).foregroundColor(.lrTextFaint)
            }
            .frame(maxWidth: .infinity).padding(.vertical, 40)
        }
    }

    // MARK: 数据加载
    private func load() async {
        loading = true
        defer { loading = false }
        // 通过 ApiClient 直接打 /api/trips, 容错解析
        guard let url = URL(string: ApiClient.shared.baseURL.appendingPathComponent("api/trips").absoluteString + "?vin=\(ApiClient.shared.selectedVIN)&days=\(days)"),
              let token = ApiClient.shared.token else { return }
        var req = URLRequest(url: url)
        req.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        do {
            let (data, _) = try await URLSession.shared.data(for: req)
            if let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any] {
                if let trips = json["trips"] as? [[String: Any]] {
                    tripData = trips.map { dictToCodable($0) }
                }
                if let s = json["summary"] as? [String: Any] {
                    summary = dictToCodable(s)
                }
            }
        } catch { /* 容错: 保持空态 */ }
    }

    private func dictToCodable(_ d: [String: Any]) -> [String: AnyCodable] {
        d.mapValues(AnyCodable.init)
    }

    // MARK: 派生
    private var dailyKm: [Double] {
        dailyRows.map { $0.km }
    }
    private var dailyRows: [(day: String, km: Double)] {
        tripData.compactMap { d in
            let km = d["km"]?.double ?? d["mileage"]?.double ?? 0
            let day = d["day"]?.string ?? d["date"]?.string ?? "--"
            return (day, km)
        }
    }
    private var totalKm: String {
        let v = summary["total_km"]?.double ?? dailyRows.reduce(0) { $0 + $1.km }
        return String(format: "%.0f", v)
    }
    private var totalKwh: String {
        let v = summary["total_kwh"]?.double ?? 0
        return String(format: "%.1f", v)
    }
    private var avgEff: String {
        let v = summary["avg_eff"]?.double ?? 0
        return String(format: "%.1f", v)
    }
}

// MARK: 汇总小卡
struct TripStat: View {
    let title: String
    let value: String
    let unit: String
    let color: Color
    var body: some View {
        GlassCard(padding: 14) {
            VStack(alignment: .leading, spacing: 8) {
                Text(title).font(.lrCaption).foregroundColor(.lrTextSub)
                HStack(alignment: .firstTextBaseline, spacing: 3) {
                    Text(value).font(.lrNum(20)).foregroundColor(.lrText)
                    Text(unit).font(.lrCaption).foregroundColor(.lrTextFaint)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}

// MARK: 简单折线图(CoreGraphics 自绘, 不引第三方库)
struct MileageChart: View {
    let data: [Double]
    var body: some View {
        GeometryReader { geo in
            let maxV = max(data.max() ?? 1, 1)
            let stepX = data.count > 1 ? geo.size.width / CGFloat(data.count - 1) : geo.size.width
            Path { path in
                for (i, v) in data.enumerated() {
                    let x = CGFloat(i) * stepX
                    let y = geo.size.height - CGFloat(v / maxV) * (geo.size.height - 10) - 5
                    if i == 0 { path.move(to: CGPoint(x: x, y: y)) }
                    else { path.addLine(to: CGPoint(x: x, y: y)) }
                }
            }
            .stroke(Color.lrGreen, lineWidth: 2.5)
            .background(
                Path { path in
                    for (i, v) in data.enumerated() {
                        let x = CGFloat(i) * stepX
                        let y = geo.size.height - CGFloat(v / maxV) * (geo.size.height - 10) - 5
                        if i == 0 { path.move(to: CGPoint(x: x, y: geo.size.height)) }
                        path.addLine(to: CGPoint(x: x, y: y))
                        path.addLine(to: CGPoint(x: x + stepX, y: geo.size.height))
                    }
                }
                .fill(Color.lrGreen.opacity(0.12))
            )
        }
    }
}
