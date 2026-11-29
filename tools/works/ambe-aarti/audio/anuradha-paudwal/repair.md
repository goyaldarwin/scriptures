# Anuradha Paudwal (YouTube sd31yGqZFlA): the track and hand-checked starts

**The track** (`recordings.json` start 900.46, end 1349.9: 15:00.46–22:29.90 of the 3641-s video sd31yGqZFlA): this song alone. Its bounds are the silences between the songs, found on the audio (the loudness in 10 ms steps falls below −42 dB, most to digital silence): before it 900.19–900.46 s, after it 1349.90–1350.24 s. Every verse is timed inside them (`make_timings.py` refuses one outside), the player starts at the first verse and stops at the end, and the listening time counts only this song.

No start is set by hand: every start is the forced aligner's (MMS, `alignment.json`), else the transcript's.
