import UIKit

/// Shown only when the library cannot be opened at all: the phone is offline and the app has not yet kept the library
/// (its very first start without internet). Once the library has opened, the site's service worker keeps it, so the app
/// opens offline and downloaded works read without the internet (☰ › Downloads).
final class OfflineView: UIView {
    var onRetry: (() -> Void)?

    override init(frame: CGRect) {
        super.init(frame: frame)
        backgroundColor = UIColor(red: 0xF6 / 255, green: 0xF6 / 255, blue: 0xF2 / 255, alpha: 1)
        let hi = Locale.preferredLanguages.first?.hasPrefix("hi") == true
        let indigo = UIColor(red: 0x2B / 255, green: 0x3A / 255, blue: 0x8C / 255, alpha: 1)
        let icon = UIImageView(image: UIImage(systemName: "wifi.slash", withConfiguration: UIImage.SymbolConfiguration(pointSize: 44, weight: .light)))
        icon.tintColor = UIColor(red: 0x64 / 255, green: 0x62 / 255, blue: 0x5C / 255, alpha: 1)
        let title = UILabel(); title.text = hi ? "इंटरनेट नहीं है" : "No internet"
        title.font = UIFont(name: "Georgia-Bold", size: 24); title.textColor = indigo; title.textAlignment = .center
        let body = UILabel(); body.numberOfLines = 0; body.textAlignment = .center; body.textColor = icon.tintColor
        body.font = UIFont(name: "Georgia", size: 16)
        body.text = hi ? "पहली बार खुलनेपर शास्त्रको इंटरनेट चाहिए। उसके बाद डाउनलोड की गई रचनाएँ बिना इंटरनेटके पढ़ी जाती हैं।"
                       : "The first time it opens, Scriptures needs the internet. After that, works you download read without it."
        var c = UIButton.Configuration.filled(); c.title = hi ? "फिर कोशिश करें" : "Try again"; c.baseBackgroundColor = indigo
        c.cornerStyle = .large; c.contentInsets = NSDirectionalEdgeInsets(top: 13, leading: 22, bottom: 13, trailing: 22)
        let retry = UIButton(configuration: c, primaryAction: UIAction { [weak self] _ in self?.onRetry?() })
        let stack = UIStackView(arrangedSubviews: [icon, title, body, retry])
        stack.axis = .vertical; stack.alignment = .center; stack.spacing = 14; stack.setCustomSpacing(24, after: body)
        stack.translatesAutoresizingMaskIntoConstraints = false
        addSubview(stack)
        NSLayoutConstraint.activate([
            stack.centerYAnchor.constraint(equalTo: centerYAnchor),
            stack.leadingAnchor.constraint(equalTo: leadingAnchor, constant: 36), stack.trailingAnchor.constraint(equalTo: trailingAnchor, constant: -36),
        ])
    }
    required init?(coder: NSCoder) { fatalError("not used") }
}
