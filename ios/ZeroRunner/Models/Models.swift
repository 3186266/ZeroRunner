import Foundation
import CoreLocation

// MARK: - 车辆
struct Vehicle: Identifiable, Codable, Hashable {
    var id: String { vin }
    let vin: String
    let carType: String
    let nickName: String
    let seriesName: String
    let plateNumber: String
    let carId: String

    enum CodingKeys: String, CodingKey {
        case vin
        case carType = "car_type"
        case nickName = "nick_name"
        case seriesName = "series_name"
        case plateNumber = "plate_number"
        case carId = "car_id"
    }

    var displayName: String {
        if !nickName.isEmpty { return nickName }
        if !seriesName.isEmpty { return seriesName }
        return carType.isEmpty ? "零跑" : carType
    }
}

// MARK: - 车况帧
struct CarState: Codable, Hashable {
    let vin: String
    let collectTime: Int64
    let soc: Double?
    let rangeKm: Double?
    let lat: Double?
    let lon: Double?
    let latGcj: Double?
    let lonGcj: Double?
    let locked: Bool?
    let charging: Bool?
    let windowsOpen: Bool?
    let sunshadeOpen: Bool?
    let tireBar: TireBar
    let acOn: Bool?
    let cabinTemp: Double?
    let speed: Double?
    let gear: Double?

    enum CodingKeys: String, CodingKey {
        case vin
        case collectTime = "collect_time"
        case soc
        case rangeKm = "range_km"
        case lat, lon
        case latGcj = "lat_gcj"
        case lonGcj = "lon_gcj"
        case locked, charging
        case windowsOpen = "windows_open"
        case sunshadeOpen = "sunshade_open"
        case tireBar = "tire_bar"
        case acOn = "ac_on"
        case cabinTemp = "cabin_temp"
        case speed, gear
    }

    var location: CLLocationCoordinate2D? {
        guard let lat, let lon else { return nil }
        return CLLocationCoordinate2D(latitude: lat, longitude: lon)
    }
    var coordinateValid: Bool { location != nil }
}

struct TireBar: Codable, Hashable {
    let fl: Double?
    let fr: Double?
    let rl: Double?
    let rr: Double?
}

// MARK: - 行程 / 能耗
struct TripDay: Codable, Hashable {
    let day: String
    let km: Double?
    let kwh: Double?
    let eff: Double?
}

struct TripsResponse: Codable {
    let trips: [[String: AnyCodable]]?
}
