import SwiftUI

// 控车页: 分区清晰 —— 车门 / 空调 / 车窗 / 座椅 / 充电 / 其它。
// 每个操作走 store.control, 成功后 toast 反馈。
struct ControlView: View {
    @EnvironmentObject var store: CarStore
    @State private var toast: String?
    @State private var acTemp: Double = 24
    @State private var seatLevel: Int = 2

    var body: some View {
        ZStack {
            AppBackground()
            ScrollView(showsIndicators: false) {
                VStack(spacing: 18) {
                    controlHeader
                    lockSection
                    climateSection
                    windowSection
                    seatSection
                    chargeSection
                    miscSection
                }
                .padding(.horizontal, 20)
                .padding(.bottom, 30)
            }
            if let t = toast { toastView(t) }
        }
    }

    private var controlHeader: some View {
        HStack {
            Text("车辆控制").font(.lrTitle).foregroundColor(.lrText)
            Spacer()
            Text("需操作密码").font(.lrCaption).foregroundColor(.lrTextFaint)
        }
        .padding(.top, 8)
    }

    // MARK: 车门
    private var lockSection: some View {
        SectionCard(title: "车门", icon: "lock.fill") {
            HStack(spacing: 12) {
                CtrlButton(title: "上锁", icon: "lock.fill", filled: true) { await run("lock") }
                CtrlButton(title: "解锁", icon: "lock.open.fill") { await run("unlock") }
            }
            HStack(spacing: 12) {
                CtrlButton(title: "后备箱", icon: "bag.fill") { await run("trunk") }
                CtrlButton(title: "关闭", icon: "bag.fill.badge.minus") { await run("trunk_close") }
            }
        }
    }

    // MARK: 空调
    private var climateSection: some View {
        SectionCard(title: "空调", icon: "snowflake") {
            // 温度滑块
            VStack(alignment: .leading, spacing: 8) {
                HStack {
                    Text("设定温度").font(.lrBody).foregroundColor(.lrTextSub)
                    Spacer()
                    Text("\(Int(acTemp))°C").font(.lrNum(18)).foregroundColor(.lrGreen)
                }
                Slider(value: $acTemp, in: 16...30, step: 1)
                    .tint(.lrGreen)
            }
            HStack(spacing: 12) {
                CtrlButton(title: "开空调", icon: "snowflake", filled: true) { await run("ac_on", value: acTemp) }
                CtrlButton(title: "关闭", icon: "xmark.circle") { await run("ac_off") }
            }
            HStack(spacing: 12) {
                CtrlButton(title: "极速制冷", icon: "wind") { await run("ac_quick", value: "boost_cool") }
                CtrlButton(title: "除雾", icon: "drop.fill") { await run("ac_quick", value: "defog") }
            }
        }
    }

    // MARK: 车窗
    private var windowSection: some View {
        SectionCard(title: "车窗", icon: "rectangle.dashed") {
            LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 12) {
                CtrlButton(title: "全开", icon: "arrow.up.right.and.arrow.down.left") { await run("window_open") }
                CtrlButton(title: "半开", icon: "arrow.left.and.right.righttriangle.left.righttriangle.right") { await run("window_half") }
                CtrlButton(title: "微开", icon: "wind") { await run("window_vent") }
                CtrlButton(title: "关闭", icon: "xmark") { await run("window_close") }
            }
        }
    }

    // MARK: 座椅
    private var seatSection: some View {
        SectionCard(title: "座椅 / 加热", icon: "chair.lounge.fill") {
            VStack(alignment: .leading, spacing: 8) {
                HStack {
                    Text("加热档位").font(.lrBody).foregroundColor(.lrTextSub)
                    Spacer()
                    HStack(spacing: 6) {
                        ForEach(0..<4) { lv in
                            Button {
                                seatLevel = lv
                            } label: {
                                Text("\(lv)").font(.lrCaption)
                                    .frame(width: 30, height: 30)
                                    .background(seatLevel == lv ? Color.lrGreen : Color.white.opacity(0.08))
                                    .foregroundColor(seatLevel == lv ? .black : .lrText)
                                    .clipShape(Circle())
                            }
                        }
                    }
                }
            }
            HStack(spacing: 12) {
                CtrlButton(title: "座椅加热", icon: "flame.fill") { await run("seat_heat", value: seatLevel) }
                CtrlButton(title: "座椅通风", icon: "fanblades.fill") { await run("seat_vent", value: seatLevel) }
            }
            HStack(spacing: 12) {
                CtrlButton(title: "方向盘加热", icon: "hand.raised.fill") { await run("steering_heat") }
                CtrlButton(title: "后视镜加热", icon: "rectangle.on.rectangle.angled") { await run("mirror_heat") }
            }
        }
    }

    // MARK: 充电
    private var chargeSection: some View {
        SectionCard(title: "充电", icon: "bolt.fill") {
            HStack(spacing: 12) {
                CtrlButton(title: "健康充电", icon: "bolt.heart.fill") { await run("healthy_charge") }
                CtrlButton(title: "电池预热", icon: "clock.fill") { await run("preheat_on") }
            }
        }
    }

    // MARK: 其它
    private var miscSection: some View {
        SectionCard(title: "其它", icon: "ellipsis.circle.fill") {
            HStack(spacing: 12) {
                CtrlButton(title: "寻车鸣笛", icon: "speaker.wave.2.fill") { await run("find_car") }
                CtrlButton(title: "遮阳帘开", icon: "sun.max.fill") { await run("sunshade") }
            }
            HStack(spacing: 12) {
                CtrlButton(title: "遮阳帘关", icon: "moon.fill") { await run("sunshade_close") }
                Spacer().frame(height: 0)
            }
        }
    }

    // MARK: 执行 + toast
    private func run(_ action: String, value: Any? = nil) async {
        let ok = await store.control(action, value: value)
        showToast(ok ? "指令已发送 ✓" : (store.lastError ?? "指令失败"))
    }

    private func showToast(_ s: String) {
        toast = s
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.6) {
            withAnimation { toast = nil }
        }
    }

    private func toastView(_ s: String) -> some View {
        VStack {
            Spacer()
            Text(s)
                .font(.lrBody).foregroundColor(.lrText)
                .padding(.horizontal, 20).padding(.vertical, 12)
                .background(.ultraThinMaterial)
                .clipShape(Capsule())
                .padding(.bottom, 40)
        }
        .transition(.move(edge: .bottom).combined(with: .opacity))
        .animation(.spring(), value: toast)
    }
}

// MARK: 分区卡片
struct SectionCard<Content: View>: View {
    let title: String
    let icon: String
    @ViewBuilder let content: Content
    init(title: String, icon: String, @ViewBuilder content: () -> Content) {
        self.title = title; self.icon = icon; self.content = content()
    }
    var body: some View {
        GlassCard {
            VStack(alignment: .leading, spacing: 14) {
                HStack(spacing: 8) {
                    Image(systemName: icon).foregroundColor(.lrGreen).font(.system(size: 14))
                    Text(title).font(.lrHead).foregroundColor(.lrText)
                }
                content
            }
        }
    }
}

// MARK: 控制按钮
struct CtrlButton: View {
    let title: String
    let icon: String
    var filled: Bool = false
    let action: () async -> Void
    @State private var loading = false

    var body: some View {
        Button {
            Task { loading = true; await action(); loading = false }
        } label: {
            HStack(spacing: 8) {
                if loading { ProgressView().controlSize(.small) }
                else { Image(systemName: icon).font(.system(size: 14)) }
                Text(title).font(.lrBody)
            }
            .foregroundColor(filled ? .black : .lrText)
            .frame(maxWidth: .infinity).padding(.vertical, 14)
            .background(
                filled ? AnyShapeStyle(Color.lrGreen)
                       : AnyShapeStyle(Color.white.opacity(0.07))
            )
            .clipShape(RoundedRectangle(cornerRadius: 14))
        }
        .disabled(loading)
    }
}
