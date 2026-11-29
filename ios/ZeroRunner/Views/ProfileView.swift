import SwiftUI

// 我的页: 车辆切换列表 + 服务器设置 + 退出登录 + 关于。
struct ProfileView: View {
    @EnvironmentObject var api: ApiClient
    @EnvironmentObject var store: CarStore
    @State private var showServerEditor = false
    @State private var serverURL = ""
    @State private var diagText = ""
    @State private var showDiag = false

    var body: some View {
        ZStack {
            AppBackground()
            ScrollView(showsIndicators: false) {
                VStack(spacing: 18) {
                    HStack {
                        Text("我的").font(.lrTitle).foregroundColor(.lrText)
                        Spacer()
                    }
                    .padding(.top, 8)

                    vehicleSection
                    serverSection
                    diagSection
                    aboutSection
                    logoutButton
                }
                .padding(.horizontal, 20)
                .padding(.bottom, 30)
            }
        }
        .sheet(isPresented: $showServerEditor) { serverEditor }
        .alert("诊断结果", isPresented: $showDiag) {
            Button("好", role: .cancel) {}
        } message: {
            Text(diagText)
        }
    }

    // MARK: 诊断(收不到验证码时点这里看后端真实返回)
    private var diagSection: some View {
        GlassCard {
            VStack(alignment: .leading, spacing: 10) {
                Text("登录诊断").font(.lrHead).foregroundColor(.lrText)
                Button {
                    Task { await runDiag() }
                } label: {
                    HStack {
                        Image(systemName: "stethoscope").foregroundColor(.lrGreen)
                        Text("检查后端与验证码状态").font(.lrBody).foregroundColor(.lrText)
                        Spacer()
                        Image(systemName: "chevron.right").foregroundColor(.lrTextFaint)
                    }
                }
                Text("收不到验证码时点此, 查看零跑云的真实返回码")
                    .font(.lrCaption).foregroundColor(.lrTextFaint)
            }
        }
    }

    private func runDiag() async {
        do {
            let d = try await api.diag()
            let risk = (d["risk_cooldown_left"]?.value as? Int) ?? 0
            let freq = (d["freq_cooldown_left"]?.value as? Int) ?? 0
            let last = d["last_sms_result"]?.value
            var lines: [String] = []
            lines.append("风控冷却: \(risk / 60) 分钟 \(risk % 60) 秒")
            lines.append("频率冷却: \(freq) 秒")
            if let m = last as? [String: Any] {
                lines.append("上次发码返回: \(m)")
            } else {
                lines.append("尚无发码记录")
            }
            diagText = lines.joined(separator: "\n")
        } catch {
            diagText = "读取失败: \(error.zh)\n请确认后端已启动、地址填写正确"
        }
        showDiag = true
    }

    // MARK: 车辆切换
    private var vehicleSection: some View {
        GlassCard {
            VStack(alignment: .leading, spacing: 12) {
                Text("我的车辆").font(.lrHead).foregroundColor(.lrText)
                ForEach(api.vehicles) { v in
                    Button {
                        api.selectedVIN = v.vin
                    } label: {
                        HStack {
                            Image(systemName: "car.fill")
                                .foregroundColor(v.vin == api.selectedVIN ? .lrGreen : .lrTextSub)
                            VStack(alignment: .leading, spacing: 2) {
                                Text(v.displayName).font(.lrBody).foregroundColor(.lrText)
                                Text(v.vin).font(.lrCaption).foregroundColor(.lrTextFaint)
                            }
                            Spacer()
                            if v.vin == api.selectedVIN {
                                Image(systemName: "checkmark.circle.fill").foregroundColor(.lrGreen)
                            }
                        }
                        .padding(.vertical, 6)
                    }
                }
            }
        }
    }

    // MARK: 服务器设置
    private var serverSection: some View {
        GlassCard {
            VStack(alignment: .leading, spacing: 12) {
                Text("服务器").font(.lrHead).foregroundColor(.lrText)
                Button {
                    serverURL = api.baseURL.absoluteString
                    showServerEditor = true
                } label: {
                    HStack {
                        VStack(alignment: .leading, spacing: 4) {
                            Text("后端网关地址").font(.lrBody).foregroundColor(.lrText)
                            Text(api.baseURL.absoluteString).font(.lrCaption).foregroundColor(.lrTextSub)
                        }
                        Spacer()
                        Image(systemName: "chevron.right").foregroundColor(.lrTextFaint)
                    }
                }
                Text("部署 Python 网关后在此填写, 如 http://192.168.1.10:8787")
                    .font(.lrCaption).foregroundColor(.lrTextFaint)
            }
        }
    }

    // MARK: 关于
    private var aboutSection: some View {
        GlassCard {
            VStack(alignment: .leading, spacing: 10) {
                HStack {
                    Text("版本").foregroundColor(.lrTextSub)
                    Spacer()
                    Text("1.0.0").foregroundColor(.lrText)
                }
                HStack {
                    Text("数据来源").foregroundColor(.lrTextSub)
                    Spacer()
                    Text("零跑云 (第三方逆向)").foregroundColor(.lrText)
                }
                HStack {
                    Text("协议来源").foregroundColor(.lrTextSub)
                    Spacer()
                    Text("ha-leapmotor-cn").foregroundColor(.lrText)
                }
                .font(.lrCaption)
            }
            .font(.lrBody)
        }
    }

    private var logoutButton: some View {
        Button {
            store.stopPolling()
            api.isLoggedIn = false
            api.token = nil
        } label: {
            Text("退出登录").font(.lrHead).foregroundColor(.lrRed)
                .frame(maxWidth: .infinity).padding(.vertical, 16)
                .background(Color.lrRed.opacity(0.12))
                .clipShape(RoundedRectangle(cornerRadius: 18))
        }
    }

    private var serverEditor: some View {
        NavigationStack {
            ZStack {
                AppBackground()
                VStack(spacing: 20) {
                    TextField("http://192.168.1.10:8787", text: $serverURL)
                        .keyboardType(.URL).autocapitalization(.none)
                        .padding().background(Color.lrCard)
                        .clipShape(RoundedRectangle(cornerRadius: 16))
                        .foregroundColor(.lrText)
                    Button {
                        if !serverURL.trimmingCharacters(in: .whitespaces).isEmpty {
                            api.setBaseURL(serverURL)
                            UserDefaults.standard.set(serverURL, forKey: "zerorun.serverURL")
                            showServerEditor = false
                        }
                    } label: {
                        Text("保存").font(.lrHead).foregroundColor(.black)
                            .frame(maxWidth: .infinity).padding(.vertical, 16)
                            .background(Color.lrGreen).clipShape(RoundedRectangle(cornerRadius: 18))
                    }
                    Spacer()
                }
                .padding(24)
            }
            .navigationTitle("服务器地址")
            .navigationBarTitleDisplayMode(.inline)
            .preferredColorScheme(.dark)
        }
        .presentationDetents([.height(260)])
    }
}
