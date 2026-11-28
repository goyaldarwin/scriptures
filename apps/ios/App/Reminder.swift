import Foundation
import UserNotifications

/// The daily reading reminder (☰ › More settings › Daily reading): set by the phone itself, so it comes with or without the
/// internet and nothing is sent anywhere. One repeating notification per chosen weekday at the chosen time; the website
/// sends {on, hour, minute, days[7] (Sunday first), title, body, path} whenever any of them changes.
enum Reminder {
    static let prefix = "daily-reading-"

    static func schedule(_ m: [String: Any], done: @escaping (Bool) -> Void) {
        let center = UNUserNotificationCenter.current()
        center.removePendingNotificationRequests(withIdentifiers: (1...7).map { prefix + String($0) })
        guard m["on"] as? Bool == true else { done(true); return }
        center.requestAuthorization(options: [.alert, .sound, .badge]) { allowed, _ in
            guard allowed else { DispatchQueue.main.async { done(false) }; return }
            let hour = m["hour"] as? Int ?? 6, minute = m["minute"] as? Int ?? 30
            let days = (m["days"] as? [Int]) ?? Array(repeating: 1, count: 7)
            let content = UNMutableNotificationContent()
            content.title = m["title"] as? String ?? "Scriptures"
            content.body = m["body"] as? String ?? ""
            content.sound = .default
            content.userInfo = ["path": m["path"] as? String ?? Config.startPath]
            for (i, on) in days.enumerated() where on != 0 && i < 7 {
                var when = DateComponents(); when.weekday = i + 1; when.hour = hour; when.minute = minute   // weekday 1 = Sunday
                let req = UNNotificationRequest(identifier: prefix + String(i + 1), content: content,
                                                trigger: UNCalendarNotificationTrigger(dateMatching: when, repeats: true))
                center.add(req)
            }
            DispatchQueue.main.async { done(true) }
        }
    }
}
