// Today's verse, shared by the app and the widget. The list is the website's app/verses-<app>.json (made by
// tools/site/build.py): a year of short verses whose Hindi and English meanings are our own. Day d, counted in local days
// since 2000-01-01, shows verse d mod the list's length — the same count as todayVerse() in tools/site/app.js, so the
// widget, the reminder and the app agree, and every phone shows the same verse on the same day.
import Foundation

struct Verse: Codable, Equatable {
    let w: String
    let id: String
    let v: [String]
    let title: [String: String]
    let m: [String: String]
}

enum TodayVerse {
    static var listURL: URL { URL(string: "https://\(Config.host)/app/verses-\(Config.appId).json")! }
    static var shared: UserDefaults { UserDefaults(suiteName: Config.appGroup) ?? .standard }

    /// local days since 2000-01-01
    static func dayNumber(_ date: Date = Date()) -> Int {
        var utc = Calendar(identifier: .gregorian); utc.timeZone = TimeZone(identifier: "UTC")!
        let local = Calendar.current.dateComponents([.year, .month, .day], from: date)
        let day = utc.date(from: local)!, start = utc.date(from: DateComponents(year: 2000, month: 1, day: 1))!
        return Int((day.timeIntervalSince(start) / 86400).rounded(.down))
    }

    static func pick(_ list: [Verse], on date: Date = Date()) -> Verse? {
        list.isEmpty ? nil : list[((dayNumber(date) % list.count) + list.count) % list.count]
    }

    /// the list kept from the last fetch (the widget shows a verse without the internet)
    static func cached() -> [Verse] {
        guard let d = shared.data(forKey: "verses") else { return [] }
        return (try? JSONDecoder().decode([Verse].self, from: d)) ?? []
    }

    static func fetch() async -> [Verse] {
        var req = URLRequest(url: listURL); req.cachePolicy = .reloadRevalidatingCacheData; req.timeoutInterval = 15
        if let (d, r) = try? await URLSession.shared.data(for: req), (r as? HTTPURLResponse)?.statusCode == 200,
           let list = try? JSONDecoder().decode([Verse].self, from: d), !list.isEmpty {
            shared.set(d, forKey: "verses"); return list
        }
        return cached()
    }

    /// the language the reader chose in the app (हिं · En), sent by the website through the bridge
    static var language: String {
        get { shared.string(forKey: "lang") ?? (Locale.preferredLanguages.first?.hasPrefix("hi") == true ? "hi" : "en") }
        set { shared.set(newValue, forKey: "lang") }
    }

    /// opens the app at today's verse
    static var openURL: URL { URL(string: "\(Config.urlScheme)://today")! }
}
