import SwiftUI
import MapKit

// 定位页: Apple 地图上显示车辆当前位置。坐标已是 WGS-84(苹果地图口径)。
// 用 MKMapView(UIViewRepresentable) 而非 SwiftUI Map, 兼容 iOS 16。
struct LocationView: View {
    @EnvironmentObject var store: CarStore
    @State private var region = MKCoordinateRegion(
        center: CLLocationCoordinate2D(latitude: 31.23, longitude: 121.47),
        span: MKCoordinateSpan(latitudeDelta: 0.05, longitudeDelta: 0.05)
    )
    @State private var follow = true

    var body: some View {
        ZStack(alignment: .top) {
            MapViewRepresentable(region: $region, coordinate: store.state?.location)
                .ignoresSafeArea(edges: .bottom)

            // 顶部信息卡
            VStack(spacing: 12) {
                HStack {
                    VStack(alignment: .leading, spacing: 4) {
                        Text("实时位置").font(.lrHead).foregroundColor(.lrText)
                        Text(coordText).font(.lrCaption).foregroundColor(.lrTextSub)
                    }
                    Spacer()
                    Button { follow = true; recenter() } label: {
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
        // iOS 16 版本 onChange 只有一个参数闭包
        .onChange(of: store.state?.collectTime) { _ in
            guard follow, let coord = store.state?.location else { return }
            recenter(to: coord)
        }
    }

    private func recenter(to coord: CLLocationCoordinate2D? = nil) {
        let c = coord ?? store.state?.location
        guard let c else { return }
        withAnimation {
            region = MKCoordinateRegion(center: c,
                span: MKCoordinateSpan(latitudeDelta: 0.04, longitudeDelta: 0.04))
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

// MARK: - MKMapView 包装
struct MapViewRepresentable: UIViewRepresentable {
    @Binding var region: MKCoordinateRegion
    var coordinate: CLLocationCoordinate2D?

    func makeUIView(context: Context) -> MKMapView {
        let map = MKMapView(frame: .zero)
        map.showsUserLocation = false
        map.isUserInteractionEnabled = true
        return map
    }

    func updateUIView(_ map: MKMapView, context: Context) {
        map.setRegion(region, animated: true)
        // 移除旧标注
        map.removeAnnotations(map.annotations.filter { $0 is MKPointAnnotation })
        if let coord = coordinate {
            let pin = MKPointAnnotation()
            pin.coordinate = coord
            pin.title = "车辆"
            map.addAnnotation(pin)
        }
    }
}
