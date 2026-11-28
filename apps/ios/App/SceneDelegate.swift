import UIKit

final class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?

    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        guard let ws = scene as? UIWindowScene else { return }
        if let url = connectionOptions.urlContexts.first?.url { WebViewController.pendingPath = Self.path(for: url) }
        let w = UIWindow(windowScene: ws)
        w.rootViewController = WebViewController()
        w.makeKeyAndVisible()
        window = w
    }

    // scriptures://today (the widget) opens today's verse
    func scene(_ scene: UIScene, openURLContexts URLContexts: Set<UIOpenURLContext>) {
        guard let url = URLContexts.first?.url, let p = Self.path(for: url) else { return }
        WebViewController.current?.open(path: p)
    }

    static func path(for url: URL) -> String? {
        guard url.scheme == Config.urlScheme else { return nil }
        switch url.host {
        case "today": return Config.startPath + "&today=1"
        default: return Config.startPath
        }
    }
}
