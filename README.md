# THE WORLD TODAY — EVENING EDITION

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/soundnesskhusus/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/soundnesskhusus/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

![THE WORLD TODAY — EVENING EDITION](entry.png)

One page, six stories: the world as reported on **Friday, 27 November
2026**. This is the evening edition of the day's front page — the
daytime edition covered the New Zealand election, the OPEC pressure,
the Mecca defence pact, the Latvian airspace drone, China's factory
profits and the Duterte trial. None of those stories appear here.

## The six stories

1. **Thanksgiving storm** knocks out power to nearly a million homes
   across the US East Coast and forces the 100th Macy's parade to be
   postponed for the first time ever over weather.
2. **India's election body** fixes a website flaw that exposed voter
   names, phone numbers and ID documents, after Reuters found it.
3. **Zelenskiy** says calling Putin "my friend" is like befriending
   Hitler, in a BBC interview.
4. **Famine risk** grows in 16 hunger hotspots, the UN's FAO and WFP
   warn, with Sudan and South Sudan at gravest risk.
5. **Marc Márquez** quits MotoGP on top, days after a record-equalling
   eighth premier-class title.
6. **Russian sabotage** in Europe is up 16%, the IISS finds, with
   arson doubled and bomb attacks nearly tripled.

Sources: Reuters wire, 27 Nov 2026; FAO / WFP Hunger Hotspots; MotoGP;
IISS; BBC.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` checks `entry.png` end to end — PNG signature, IHDR size
(1024x1024, 8-bit RGB, no interlace), every chunk's CRC, the IDAT
payloads decompressed and every scanline unfiltered, a few pixels
sampled to prove the page is not blank — then writes a verified copy
to `MAKEFUN_OUTPUT_DIR` (default `/output`) and confirms its digest
matches the source.

## Bounty

Entry for [news-image-20261127](https://make.fun/bounty/news-image-20261127)
on make.fun — "Sum up 27 November's world news in one image".

## License

MIT. See [LICENSE](LICENSE).
