import SwiftUI

@main
struct ZeroRunnerApp: App {
    @StateObject private var api = ApiClient.shared
    @StateObject private var store = CarStore()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(api)
                .environmentObject(store)
                .preferredColorScheme(.dark)
                .tint(Color.lrGreen)
        }
    }
}
