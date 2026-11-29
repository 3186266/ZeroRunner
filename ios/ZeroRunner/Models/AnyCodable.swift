import Foundation

// 轻量 Codable 包装, 用来接住任意 JSON 值(行程/能耗接口字段不固定)。
struct AnyCodable: Codable, Hashable {
    let value: Any

    init(_ value: Any) { self.value = value }

    init(from decoder: Decoder) throws {
        let c = try decoder.singleValueContainer()
        if c.decodeNil() { value = NSNull() }
        else if let b = try? c.decode(Bool.self) { value = b }
        else if let i = try? c.decode(Int.self) { value = i }
        else if let d = try? c.decode(Double.self) { value = d }
        else if let s = try? c.decode(String.self) { value = s }
        else if let a = try? c.decode([AnyCodable].self) { value = a.map(\.value) }
        else if let o = try? c.decode([String: AnyCodable].self) { value = o.mapValues(\.value) }
        else { value = NSNull() }
    }

    func encode(to encoder: Encoder) throws {
        var c = encoder.singleValueContainer()
        switch value {
        case is Null: try c.encodeNil()
        case let b as Bool: try c.encode(b)
        case let i as Int: try c.encode(i)
        case let d as Double: try c.encode(d)
        case let s as String: try c.encode(s)
        case let a as [Any]: try c.encode(a.map(AnyCodable.init))
        case let o as [String: Any]: try c.encode(o.mapValues(AnyCodable.init))
        default: try c.encodeNil()
        }
    }

    static func == (l: AnyCodable, r: AnyCodable) -> Bool {
        String(describing: l.value) == String(describing: r.value)
    }
}

extension AnyCodable {
    var string: String? { value as? String }
    var double: Double? { value as? Double ?? (value as? Int).map(Double.init) }
    var int: Int? { value as? Int ?? (value as? Double).map(Int.init) }
    var bool: Bool? { value as? Bool }
    var array: [Any]? { value as? [Any] }
    var dict: [String: Any]? { value as? [String: Any] }
}
