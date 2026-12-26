import UIKit
import WebKit
import UserNotifications
import WidgetKit

/// The library: https://<host><startPath> in a web view, as on Android, so every correction, meaning, work and timing
/// published on the website reaches the app at once. The website talks to the app through the "scriptures" message
/// handler (NATIVE in tools/site/app.js): the daily reminder, the share sheet, and the widget's language.
final class WebViewController: UIViewController, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler {
    static weak var current: WebViewController?
    static var pendingPath: String?

    private var web: WKWebView!
    private let offline = OfflineView()
    private var lastURL: URL?
    private var themeWatch: NSKeyValueObservation?

    override func viewDidLoad() {
        super.viewDidLoad()
        WebViewController.current = self
        view.backgroundColor = UIColor(red: 0x2B / 255, green: 0x3A / 255, blue: 0x8C / 255, alpha: 1)   // the site's theme-color until the page says otherwise
        let paper = UIColor(red: 0xF6 / 255, green: 0xF6 / 255, blue: 0xF2 / 255, alpha: 1)

        let conf = WKWebViewConfiguration()
        conf.limitsNavigationsToAppBoundDomains = true        // what lets the site's service worker run (offline reading)
        conf.allowsInlineMediaPlayback = true                  // the recordings play in the page, not full screen
        conf.mediaTypesRequiringUserActionForPlayback = []
        conf.userContentController.add(LeakFree(self), name: "scriptures")
        conf.websiteDataStore = .default()

        web = WKWebView(frame: .zero, configuration: conf)
        web.navigationDelegate = self
        web.uiDelegate = self
        web.allowsBackForwardNavigationGestures = true
        web.scrollView.contentInsetAdjustmentBehavior = .never   // the page pads itself (viewport-fit=cover)
        web.isOpaque = false; web.backgroundColor = paper
        web.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(web)
        offline.translatesAutoresizingMaskIntoConstraints = false
        offline.isHidden = true
        offline.onRetry = { [weak self] in self?.reload() }
        view.addSubview(offline)
        NSLayoutConstraint.activate([
            web.topAnchor.constraint(equalTo: view.safeAreaLayoutGuide.topAnchor), web.bottomAnchor.constraint(equalTo: view.bottomAnchor),
            web.leadingAnchor.constraint(equalTo: view.leadingAnchor), web.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            offline.topAnchor.constraint(equalTo: view.topAnchor), offline.bottomAnchor.constraint(equalTo: view.bottomAnchor),
            offline.leadingAnchor.constraint(equalTo: view.leadingAnchor), offline.trailingAnchor.constraint(equalTo: view.trailingAnchor),
        ])
        // the bar behind the clock takes the page's theme-color (indigo, or near black in the dark theme), as on Android
        themeWatch = web.observe(\.themeColor, options: [.initial, .new]) { [weak self] w, _ in
            guard let self, let c = w.themeColor else { return }
            self.view.backgroundColor = c; self.setNeedsStatusBarAppearanceUpdate()
        }
        open(path: WebViewController.pendingPath ?? Config.startPath)
        WebViewController.pendingPath = nil
    }

    func open(path: String) {
        guard path.hasPrefix("/"), !path.hasPrefix("//"),
              let url = URL(string: "https://\(Config.host)\(path)"),
              url.scheme == "https", url.host == Config.host else { return }
        lastURL = url
        offline.isHidden = true
        web.load(URLRequest(url: url))
    }

    private func reload() { open(path: lastURL.map { $0.path + ($0.query.map { "?" + $0 } ?? "") } ?? Config.startPath) }

    // MARK: the website's messages (tools/site/app.js nativeSend)
    func userContentController(_ uc: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.frameInfo.isMainFrame,
              message.frameInfo.securityOrigin.protocol == "https",
              message.frameInfo.securityOrigin.host == Config.host,
              let m = message.body as? [String: Any], let type = m["type"] as? String else { return }
        switch type {
        case "reminder": Reminder.schedule(m) { [weak self] allowed in
            if !allowed { self?.web.evaluateJavaScript("window.__native && window.__native({type: 'reminder-denied'})") }
        }
        case "share":
            guard let text = m["text"] as? String else { return }
            let sheet = UIActivityViewController(activityItems: [text], applicationActivities: nil)
            sheet.popoverPresentationController?.sourceView = view
            present(sheet, animated: true)
        case "widget":
            if let lang = m["lang"] as? String, lang != TodayVerse.language { TodayVerse.language = lang; WidgetCenter.shared.reloadAllTimelines() }
        default: break
        }
    }

    // MARK: links and pages
    // the library's own pages stay in the app; any other site (a source's page, YouTube's own site) opens in Safari,
    // and mailto: (Contact us) in Mail
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction) async -> WKNavigationActionPolicy {
        guard let url = action.request.url else { return .cancel }
        let inFrame = action.targetFrame?.isMainFrame == false
        if url.scheme == "mailto" || url.scheme == "tel" { await UIApplication.shared.open(url); return .cancel }
        if url.scheme == "about" || url.scheme == "blob" || url.scheme == "data" || inFrame { return .allow }
        if url.scheme == "https" && url.host == Config.host { return .allow }
        if ["http", "https"].contains(url.scheme ?? "") { await UIApplication.shared.open(url); return .cancel }
        return .cancel
    }

    // target="_blank" (the privacy policy): in the app when it is the library's, else Safari
    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for action: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = action.request.url {
            if url.scheme == "https" && url.host == Config.host { webView.load(action.request) }
            else if ["http", "https", "mailto", "tel"].contains(url.scheme ?? "") { UIApplication.shared.open(url) }
        }
        return nil
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) { offline.isHidden = true }

    // nothing to show: the phone is offline and the app has never kept the library (its first start without internet)
    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        let e = error as NSError
        if e.domain == NSURLErrorDomain && [NSURLErrorNotConnectedToInternet, NSURLErrorNetworkConnectionLost, NSURLErrorTimedOut, NSURLErrorCannotFindHost, NSURLErrorCannotConnectToHost].contains(e.code) {
            offline.isHidden = false
        }
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) { webView.reload() }

    override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }   // light text on the indigo or dark bar
}

/// the message handler holds its controller weakly (WKUserContentController keeps a strong reference)
private final class LeakFree: NSObject, WKScriptMessageHandler {
    weak var to: WKScriptMessageHandler?
    init(_ to: WKScriptMessageHandler) { self.to = to }
    func userContentController(_ uc: WKUserContentController, didReceive m: WKScriptMessage) { to?.userContentController(uc, didReceive: m) }
}
