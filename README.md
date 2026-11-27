# 27 November 2026 — World News in One Image

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/soundnesskhusus/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/soundnesskhusus/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

Entry for the [make.fun bounty "Sum up 27 November's world news in one
image"](https://make.fun/bounty/news-image-20261127).

A newspaper front page that sums up Friday 27 November 2026 in six
verified stories, each first reported that day: New Zealand's hung
parliament — Luxon's coalition one seat short of a majority, with the
new centrist Opportunity Party holding the balance of power; the US
pressing Venezuela and Iraq to quit OPEC; Erdogan signing the Mecca
defence pact, completing Turkey's ratification; a drone briefly
violating Latvian airspace as NATO jets scrambled; China's factory
profits jumping 20.1% in October; and Rodrigo Duterte going on trial
at the ICC on Monday.

## How it works

`main.py` copies the bundled `entry.png` (1024x1024, drawn in-session
with Pillow) to `/output/entry.png` and checks it is a valid PNG of
the right size and under the 1 MiB cap, with a proper IEND chunk.
No network, no randomness: two runs write identical bytes.

Run it locally with:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
