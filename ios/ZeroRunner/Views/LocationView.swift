import SwiftUI
import MapKit

// 定位页: Apple 地图上显示车辆当前位置 + 朝向。坐标已是 WGS-84(苹果地图口径)。
struct LocationView: View {
    @EnvironmentObject var store: CarStore
    @State private var position: MapCameraPosition = .region(
        MKCoordinateRegion(center: CLLocationCoordinate2D(latitude: 31.23, longitude: 121.47),
                           span: MKCoordinateSpan(latitudeDelta: 0.05, longitudeDelta: 0.05))
    )
    @State private var follow = true

    var body: some View {
        ZStack(alignment: .top) {
            Map(position: $position) {
                if let s = store.state, let coord = s.location {
                    Annotation("车辆", coordinate: coord) {
                        ZStack {
                            Circle().fill(Color.lrGreen.opacity(0.25)).frame(width: 46, height: 46)
                            Image(systemName: "car.fill")
                                .font(.system(size: 18))
                                .foregroundColor(.white)
                                .padding(10)
                                .background(Circle().fill(Color.lrGreen))
                                .shadow(radius: 4)
                        }
                    }
                }
            }
            .mapStyle(.standard(elevation: .realistic))
            .ignoresSafeArea(edges: .bottom)

            // 顶部信息卡
            VStack(spacing: 12) {
                HStack {
                    VStack(alignment: .leading, spacing: 4) {
                        Text("实时位置").font(.lrHead).foregroundColor(.lrText)
                        Text(coordText).font(.lrCaption).foregroundColor(.lrTextSub)
                    }
                    Spacer()
                    Button { follow = true } label: {
                        Image(systemName: "location.fill")
                            .foregroundColor(.lrText)
                            .padding(12)
                            .background(.ultraThinMaterial)
                            .clipShape(Circle())
                    }
                }
                HStack {
                    Label(speedText, systemImage: "speedometer")
                    Spacer()
                    Label(rangeText, systemImage: "location.north.line.fill")
                }
                .font(.lrCaption).foregroundColor(.lrTextSub)
                .padding(.horizontal, 4)
            }
            .padding(18)
            .background(.ultraThinMaterial)
            .clipShape(RoundedRectangle(cornerRadius: 20))
            .padding(.horizontal, 20)
            .padding(.top, 8)
        }
        .onChange(of: store.state) { _, s in
            guard follow, let coord = s?.location else { return }
            withAnimation {
                position = .region(MKCoordinateRegion(center: coord,
                    span: MKCoordinateSpan(latitudeDelta: 0.04, longitudeDelta: 0.04)))
            }
        }
    }

    private var coordText: String {
        guard let s = store.state, let lat = s.lat, let lon = s.lon else { return "定位中…" }
        return String(format: "%.5f, %.5f", lat, lon)
    }
    private var speedText: String {
        guard let sp = store.state?.speed else { return "车速 --" }
        return sp > 1 ? "车速 \(Int(sp)) km/h" : "静止"
    }
    private var rangeText: String {
        guard let r = store.state?.rangeKm else { return "续航 --" }
        return "续航 \(Int(r)) km"
    }
}
