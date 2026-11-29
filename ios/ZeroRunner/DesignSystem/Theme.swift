import SwiftUI

// MARK: - 零跑品牌色 / 设计令牌
// 深色玻璃拟态 + 零跑品牌绿。所有页面共用, 保证底栏分类之外视觉统一。
extension Color {
    /// 零跑品牌绿(主强调色)
    static let lrGreen = Color(red: 0.18, green: 0.85, blue: 0.46)
    static let lrGreenDeep = Color(red: 0.10, green: 0.62, blue: 0.34)

    /// 背景层次
    static let lrBg = Color(red: 0.05, green: 0.06, blue: 0.08)
    static let lrBgElevated = Color(red: 0.10, green: 0.12, blue: 0.15)
    static let lrCard = Color(red: 0.13, green: 0.15, blue: 0.18).opacity(0.72)

    /// 文本层次
    static let lrText = Color.white
    static let lrTextSub = Color.white.opacity(0.55)
    static let lrTextFaint = Color.white.opacity(0.32)

    /// 语义色
    static let lrBlue = Color(red: 0.30, green: 0.66, blue: 1.0)
    static let lrOrange = Color(red: 1.0, green: 0.62, blue: 0.20)
    static let lrRed = Color(red: 1.0, green: 0.34, blue: 0.38)
}

// MARK: - 字体
extension Font {
    static func lrNum(_ size: CGFloat, _ weight: Font.Weight = .bold) -> Font {
        .system(size: size, weight: weight, design: .rounded)
    }
    static let lrTitle = Font.system(size: 22, weight: .bold, design: .rounded)
    static let lrHead = Font.system(size: 17, weight: .semibold, design: .rounded)
    static let lrBody = Font.system(size: 15, weight: .regular, design: .rounded)
    static let lrCaption = Font.system(size: 12, weight: .medium, design: .rounded)
}

// MARK: - 通用玻璃卡片容器
struct GlassCard<Content: View>: View {
    let content: Content
    var padding: CGFloat = 16

    init(padding: CGFloat = 16, @ViewBuilder content: () -> Content) {
        self.padding = padding
        self.content = content()
    }

    var body: some View {
        content
            .padding(padding)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(
                RoundedRectangle(cornerRadius: 22, style: .continuous)
                    .fill(Color.lrCard)
                    .overlay(
                        RoundedRectangle(cornerRadius: 22, style: .continuous)
                            .stroke(Color.white.opacity(0.08), lineWidth: 1)
                    )
            )
            .shadow(color: .black.opacity(0.25), radius: 12, x: 0, y: 6)
    }
}

// MARK: - 区块标题
struct SectionTitle: View {
    let text: String
    init(_ text: String) { self.text = text }
    var body: some View {
        Text(text)
            .font(.lrHead)
            .foregroundColor(.lrText)
            .padding(.leading, 4)
    }
}

// MARK: - 主背景
struct AppBackground: View {
    var body: some View {
        ZStack {
            Color.lrBg.ignoresSafeArea()
            // 顶部一抹绿色辉光
            Circle()
                .fill(Color.lrGreen.opacity(0.18))
                .frame(width: 420, height: 420)
                .blur(radius: 120)
                .offset(x: 120, y: -260)
            Circle()
                .fill(Color.lrBlue.opacity(0.10))
                .frame(width: 320, height: 320)
                .blur(radius: 120)
                .offset(x: -160, y: 320)
        }
        .ignoresSafeArea()
    }
}
