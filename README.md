# news-image-20261126 — b17 (numbers, layout V15)

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b17-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b17-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**:
50 stories — 3 heroes + 10 cards + 37 ALSO — across 15+ regions.

## The day in brief

- **Hero 1 — New York [C]:** Macy's 100th Thanksgiving Parade postponed,
  the first weather postponement ever; rescheduled Sat 28 Nov, 08:30 ET,
  after gusts to 60 mph grounded the giant balloons.
- **Hero 2 — Strait of Hormuz [CL]:** IRGC claims 2 tankers hit by mines,
  one a supertanker carrying 2M barrels; the claim is unverified, UKMTO
  confirms a projectile blast near a tanker 50 nm west of Dubai.
- **Hero 3 — Global markets [C]:** Markets rebound as the Trump tariff
  salvo lands softer than feared — STOXX 600 +1.6%, 14 partners, China 20%.

A DATE CHECK band names the day and lists what was deliberately excluded
(COP31 failure 22 Nov, Shenzhou-24 25 Nov, Cairo tanker blast 25 Nov,
Cartagena hostages 25 Nov, Australia–Solomon pact 25 Nov, UK energy +26%
25 Nov, Huawei verdict 24 Nov). A map strip pins 12 story locations at
their real places, and the footer cites the sources. `[C]` = confirmed, `[R]` = reported,
`[CL]` = claim, unverified.

## Layout V15

Masthead on top, DATE CHECK (2 lines), a thin timeline strip; left column
(55%): hero Macy's on top, 10 cards 2×5 below; right column (45%): a
full-height ALSO column topped by small hero blocks for Hormuz and the
tariff rebound; a full-width map strip above the sources footer. Every
scene is drawn on its own layer sized to its own box and pasted in, so no
art can cover text; every string is measured with PIL font metrics and
asserted to fit its box at build time.

## Build

```sh
python3 gen.py          # renders entry.png (1024x1024, Pillow, build time)
python3 main.py         # stdlib-only: copies entry.png to $MAKEFUN_OUTPUT_DIR
```

`main.py` is standard library only (the grader installs nothing) and copies
bytes, so both grader runs produce identical output.

## Verification

- `entry.png`: 1024x1024 px, 266135 bytes (under the 1 MiB cap).
- SHA-256: `3f15d1e43d074312753420b74550d8911c5247c0f8e49824149da61b5f86ca1f`
- Stdlib-venv simulation (venv without Pillow, different cwd, read-only
  repo copy, empty out dir): 2 runs, exit 0, output SHA-256 identical to
  `entry.png`.
- Stories: 3 heroes + 10 cards + 37 ALSO = 50; 15+ regions; DATE CHECK
  2 lines; 12 numbered map pins at real story locations.
- ALSO duplicate scan: 0 flags (no shared story, no literal duplicate).
- The Bangkok depot story is labelled "Bangkok oil depot" throughout.
