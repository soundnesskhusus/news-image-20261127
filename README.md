# 27 November 2026 — World News in One Image

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/soundnesskhusus/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/soundnesskhusus/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

My entry for the make.fun bounty
[“Sum up 27 November’s world news in one image”](https://make.fun/bounty/news-image-20261127):
a front page drawn with Pillow that fits Friday 27 November 2026 into
six panels. Every story below was first reported that day.

## The six stories

- **New Zealand votes hung** — the final count leaves Luxon’s
  coalition on 65 of 130 seats, one short of a majority, and the new
  centrist Opportunity Party holding the balance of power.
- **US pressed Venezuela and Iraq to quit OPEC** — Trump officials
  urged both founding members out and blocked Venezuela’s dues;
  Saudi Arabia’s crown prince stepped in to stop the push.
- **Erdogan signs the Mecca defence pact** — Turkey finishes
  ratifying the joint defence deal with Saudi Arabia and Pakistan.
- **Drone strays into Latvian airspace** — NATO jets scrambled as
  an unidentified drone briefly crossed the border.
- **China factory profits jump 20.1%** — October profits grew at
  the fastest pace in five months, led by electronics makers.
- **Duterte goes on trial Monday** — the former president faces
  85 murder counts at the ICC in The Hague.

## Running it

`main.py` reads the bundled `entry.png`, walks its PNG chunks to
confirm it is a complete 1024×1024 picture (right size, valid CRCs,
an IDAT chunk, a clean IEND ending), then copies it to
`$MAKEFUN_OUTPUT_DIR` (or `/output` when unset) and reads the copy
back to prove it matches byte for byte. No network, no randomness.

```sh
MAKEFUN_OUTPUT_DIR=./out python3 main.py
```
