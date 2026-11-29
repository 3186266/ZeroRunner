import SwiftUI

// 登录页: 手机号 + 短信验证码 + 操作密码(PIN)
struct LoginView: View {
    @EnvironmentObject var api: ApiClient
    @EnvironmentObject var store: CarStore

    @State private var phone = ""
    @State private var code = ""
    @State private var pwd = ""
    @State private var sending = false
    @State private var loggingIn = false
    @State private var countdown = 0
    @State private var msg = ""
    @State private var showServerEditor = false
    @State private var serverDraft = ""

    private let timer = Timer.publish(every: 1, on: .main, in: .common).autoconnect()

    var body: some View {
        ZStack {
            AppBackground()
            VStack(spacing: 28) {
                Spacer()
                logo
                phoneField
                codeField
                pwdField
                sendButton
                loginButton
                serverHint
                if !msg.isEmpty {
                    Text(msg).font(.lrCaption).foregroundColor(.lrOrange).multilineTextAlignment(.center)
                }
                Spacer()
            }
            .padding(.horizontal, 28)
        }
        .sheet(isPresented: $showServerEditor) { serverEditor }
        .onReceive(timer) { _ in
            if countdown > 0 { countdown -= 1; if countdown == 0 { sending = false } }
        }
    }

    // 登录页直接显示当前服务器地址, 一点就能改 —— 避免用户不知道要改默认占位地址
    private var serverHint: some View {
        Button {
            serverDraft = api.baseURL.absoluteString
            showServerEditor = true
        } label: {
            HStack(spacing: 6) {
                Image(systemName: "server.rack").font(.lrCaption)
                Text("服务器：\(api.baseURL.absoluteString)  点击修改")
                    .font(.lrCaption)
            }
            .foregroundColor(.lrTextFaint)
        }
    }

    private var serverEditor: some View {
        NavigationStack {
            VStack(alignment: .leading, spacing: 14) {
                Text("后端网关地址").font(.lrHead).foregroundColor(.lrText)
                Text("填运行 python server.py 的电脑局域网 IP，手机与电脑需在同一 WiFi。")
                    .font(.lrCaption).foregroundColor(.lrTextSub)
                TextField("http://192.168.1.10:8787", text: $serverDraft)
                    .textFieldStyle(.roundedBorder)
                    .keyboardType(.URL)
                    .autocapitalization(.none)
                    .disableAutocorrection(true)
                Button("保存") {
                    api.setBaseURL(serverDraft)
                    showServerEditor = false
                    msg = "服务器地址已更新"
                }
                .frame(maxWidth: .infinity).padding(.vertical, 12)
                .background(Color.lrGreen).foregroundColor(.black)
                .clipShape(RoundedRectangle(cornerRadius: 12))
                Spacer()
            }
            .padding(20)
            .navigationTitle("服务器设置")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("关闭") { showServerEditor = false }
                }
            }
        }
    }

    private var logo: some View {
        VStack(spacing: 12) {
            ZStack {
                Circle().fill(Color.lrGreen.opacity(0.18)).frame(width: 96, height: 96)
                Image(systemName: "car.2.fill")
                    .font(.system(size: 44)).foregroundColor(.lrGreen)
            }
            Text("ZeroRunner").font(.lrTitle).foregroundColor(.lrText)
            Text("零跑第三方控车").font(.lrCaption).foregroundColor(.lrTextSub)
        }
    }

    private var phoneField: some View {
        HStack {
            Image(systemName: "phone.fill").foregroundColor(.lrTextSub).frame(width: 24)
            TextField("手机号", text: $phone)
                .keyboardType(.phonePad).foregroundColor(.lrText)
        }
        .padding().background(Color.lrCard).clipShape(RoundedRectangle(cornerRadius: 16))
    }

    private var codeField: some View {
        HStack {
            Image(systemName: "number").foregroundColor(.lrTextSub).frame(width: 24)
            TextField("短信验证码", text: $code)
                .keyboardType(.numberPad).foregroundColor(.lrText)
        }
        .padding().background(Color.lrCard).clipShape(RoundedRectangle(cornerRadius: 16))
    }

    private var pwdField: some View {
        HStack {
            Image(systemName: "lock.fill").foregroundColor(.lrTextSub).frame(width: 24)
            SecureField("车辆操作密码 (4 位, 控车需要)", text: $pwd)
                .keyboardType(.numberPad).foregroundColor(.lrText)
        }
        .padding().background(Color.lrCard).clipShape(RoundedRectangle(cornerRadius: 16))
    }

    private var sendButton: some View {
        Button {
            Task { await sendCode() }
        } label: {
            Text(sending ? "\(countdown)s 后重发" : "获取验证码")
                .font(.lrBody).foregroundColor(sending ? .lrTextFaint : .lrGreen)
                .frame(maxWidth: .infinity).padding(.vertical, 14)
                .background(Color.lrGreen.opacity(0.12))
                .clipShape(RoundedRectangle(cornerRadius: 16))
        }
        .disabled(sending || phone.count < 6)
    }

    private var loginButton: some View {
        Button {
            Task { await doLogin() }
        } label: {
            Text(loggingIn ? "登录中…" : "登录")
                .font(.lrHead).foregroundColor(.black)
                .frame(maxWidth: .infinity).padding(.vertical, 16)
                .background(LinearGradient(colors: [.lrGreen, .lrGreenDeep], startPoint: .leading, endPoint: .trailing))
                .clipShape(RoundedRectangle(cornerRadius: 18))
        }
        .disabled(loggingIn || phone.isEmpty || code.isEmpty)
    }

    private func sendCode() async {
        sending = true; countdown = 60
        do {
            _ = try await api.sendCode(phone: phone)
            msg = "验证码已发送"
        } catch { msg = error.zh; sending = false; countdown = 0 }
    }

    private func doLogin() async {
        loggingIn = true; defer { loggingIn = false }
        await store.login(phone: phone, code: code, pwd: pwd)
        if store.isLoggedIn { api.isLoggedIn = true }
        else if store.lastError != nil { msg = store.lastError ?? "登录失败" }
    }
}
