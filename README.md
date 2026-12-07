# The World in One Picture — Sunday 6 December 2026

**Entry title (175 chars):** Sunday 6 December 2026: 41 dated stories, 10 regions, map, UTC timeline and date check — Bitcoin crashes to $40,833, Kyiv hit by ballistic missiles, Reko Diq hostages executed

**Contents:** 41 dated stories · 10 regions · 6 continents · world map + 28 pins · UTC timeline (15 events, 5–6 Dec) · date check (Sunday 6 December 2026) · source on every story · certainty legend (OFFICIAL / REPORTED / CLAIM) · 12 drawn scenes · LEAD: Bitcoin crashes to $40,833, lowest since Jan 2024, then rebounds Sunday to $46,400.

## Files

- `main.py` — fresh generator, Python stdlib only (no network, no system fonts, no third-party code). Includes its own 5x7 bitmap font and PNG encoder (zlib). Fully deterministic: same input → byte-identical PNG.
- `stories-20261206.json` — all story data, separate from code. Refreshed 7 Dec 2026 ~11:10 WIB (15 stories 30 Nov–4 Dec replaced with fresh 6 Dec news) + QC fixes ~11:30 WIB (Sunday, 28 real pins, Betis replaces Eisenkot duplicate, BTC percentages).
- `LICENSE` — MIT.
- `SUBMIT-20261206.md` — title, summary, submit window.

## How to run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png
```

No arguments, no network, no secrets. Output: one PNG, 1024x1024, ~206 KB (gate: ≤1 MiB, ≤1024x1024).

## Counts (verified from the data file, refresh 7 Des ~11:30 WIB)

- Stories: 41 (16 dated 6 Dec, 23 dated 5 Dec, 1 dated 4–5 Dec, 1 dated 5–6 Dec). Every story is dated; the brief is honest that 6 Dec morning news was still developing, so big 5 Dec stories that were still the headline are included with their true dates.
- Regions: 10. North America 8, Latin America 3, Western Europe 10, Eastern Europe 3, Middle East 9, North Africa 1, South Asia 3, East Asia 1, Southeast Asia 1, Global Markets 2 — sum 41.
- Certainty: 28 OFFICIAL, 12 REPORTED, 1 CLAIM (story 15: Ukraine claims troop losses down 25%).
- Map pins: 28 cities/places (counted from data; `draw_map` returns `len(data['pins'])`). Timeline: 15 UTC events (5–6 Dec). Drawn scenes: 12, illustrated with code-drawn icons, no photos (BTC chart, Kyiv, Reko Diq mine, F-16 + drone boat, Faisaliah Tower, Gaza tents, MI6 at Doha, Riyadh intercept, Wall Street sell-off, Fort Hood, Bolsonaro court, Geneva chess).

## Submit window

**7 Dec 2026, 16:00–19:00 WIB** (70–75% of the window, before the 19:00 WIB round-3 cutoff). Do NOT submit earlier. Refresh + QC fixes DONE 7 Dec morning; re-render, re-verify determinism (2 runs, identical sha256), then submit.

## Sources

Research files `../NEWS-2026-12-06.md` (initial 41 stories, each verified against ≥2 sources) + refresh research 7 Dec morning (15 fresh 6 Dec stories: AP, Reuters, CNN, Chess.com, Sportradar, Finnhub, SCMP, FAZ, i24NEWS, CENTCOM, Truth Social, Premier League, Rio Times, United24 — listed per story in the image and in `stories-20261206.json`).
