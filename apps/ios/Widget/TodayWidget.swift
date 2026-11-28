import WidgetKit
import SwiftUI

/// Today's verse on the home screen (small and medium): the verse and its meaning, our own, in the language chosen in the
/// app (हिं · En). A new verse each day, the same on every phone (Shared/TodayVerse.swift); tapping it opens that verse.
struct Entry: TimelineEntry {
    let date: Date
    let verse: Verse?
}

struct Provider: TimelineProvider {
    func placeholder(in context: Context) -> Entry { Entry(date: Date(), verse: TodayVerse.pick(TodayVerse.cached())) }

    func getSnapshot(in context: Context, completion: @escaping (Entry) -> Void) {
        let cached = TodayVerse.cached()
        if !cached.isEmpty || context.isPreview { completion(Entry(date: Date(), verse: TodayVerse.pick(cached))); return }
        Task { completion(Entry(date: Date(), verse: TodayVerse.pick(await TodayVerse.fetch()))) }
    }

    // one entry for today, and the next at local midnight; the list is fetched again then (a new year of verses after a build)
    func getTimeline(in context: Context, completion: @escaping (Timeline<Entry>) -> Void) {
        Task {
            let list = await TodayVerse.fetch(), now = Date()
            let midnight = Calendar.current.startOfDay(for: Calendar.current.date(byAdding: .day, value: 1, to: now)!)
            completion(Timeline(entries: [Entry(date: now, verse: TodayVerse.pick(list, on: now)), Entry(date: midnight, verse: TodayVerse.pick(list, on: midnight))],
                                policy: .after(midnight.addingTimeInterval(60))))
        }
    }
}

private let indigo = Color(red: 0x2B / 255, green: 0x3A / 255, blue: 0x8C / 255)
private let paper = Color(red: 0xF6 / 255, green: 0xF6 / 255, blue: 0xF2 / 255)
private let ink = Color(red: 0x1D / 255, green: 0x1C / 255, blue: 0x1A / 255)
private let muted = Color(red: 0x64 / 255, green: 0x62 / 255, blue: 0x5C / 255)
private let soft = Color(red: 0xD7 / 255, green: 0xDB / 255, blue: 0xEE / 255)

struct TodayView: View {
    @Environment(\.widgetFamily) var family
    let entry: Entry
    var hi: Bool { TodayVerse.language == "hi" }
    var label: String { hi ? "आजका पद" : "TODAY'S VERSE" }

    var body: some View {
        Group {
            if let v = entry.verse {
                if family == .systemSmall { small(v) } else { medium(v) }
            } else {
                VStack(alignment: .leading, spacing: 6) {
                    Text(label).font(.caption2.weight(.bold)).foregroundStyle(family == .systemSmall ? soft : indigo)
                    Text(hi ? "इंटरनेट मिलते ही आजका पद यहाँ होगा।" : "Today's verse appears here once the phone is online.")
                        .font(.system(.footnote, design: .serif)).foregroundStyle(family == .systemSmall ? .white : ink)
                }
            }
        }
        .widgetURL(TodayVerse.openURL)
        .containerBackground(for: .widget) { family == .systemSmall ? indigo : paper }
    }

    func small(_ v: Verse) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(label).font(.caption2.weight(.bold)).foregroundStyle(soft)
            Text(v.v.joined(separator: " ")).font(.system(size: 15, weight: .semibold, design: .serif)).foregroundStyle(.white)
                .lineLimit(5).minimumScaleFactor(0.8)
            Spacer(minLength: 0)
            Text(v.title[hi ? "hi" : "en"] ?? "").font(.caption2).foregroundStyle(soft).lineLimit(1)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    func medium(_ v: Verse) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Text(label).font(.caption2.weight(.bold)).foregroundStyle(indigo)
                Spacer()
                Text(v.title[hi ? "hi" : "en"] ?? "").font(.caption2).foregroundStyle(muted).lineLimit(1)
            }
            Text(v.v.joined(separator: "\n")).font(.system(size: 15, weight: .bold, design: .serif)).foregroundStyle(ink)
                .lineLimit(2).minimumScaleFactor(0.75)
            Text(v.m[hi ? "hi" : "en"] ?? "").font(.system(size: 13, design: .serif)).foregroundStyle(ink.opacity(0.85))
                .lineLimit(3).minimumScaleFactor(0.85)
            Spacer(minLength: 0)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

@main
struct TodayWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "today-verse", provider: Provider()) { TodayView(entry: $0) }
            .configurationDisplayName("Today's verse · आजका पद")
            .description("A verse and its meaning each day.")
            .supportedFamilies([.systemSmall, .systemMedium])
    }
}
