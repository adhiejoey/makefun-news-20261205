# 5 December 2026 in one image

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/adhiejoey/makefun-news-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/adhiejoey/makefun-news-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

An entry for [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205)
($100, make.fun). One 1024x1024 image of Saturday 5 December 2026: Russian
strikes kill 25 in Kyiv, winter storms flood displacement camps in Gaza, and
Bitcoin crashes below $45,000 — down 15% in a day.

## The image

* **Hero map** — a schematic world map with pulsing markers on Kyiv
  (25 killed, German embassy damaged) and Gaza (camps flooded), plus a
  Bitcoin chart whose price line breaks through the $45,000 line to a
  $42,000 low.
* **The diagonal** — a red band cuts the whole image: **-15% IN A DAY**.
* **Three panels** — Kyiv, Gaza, crypto, each with its big number.
* **UTC timeline** — Bitcoin through the day: 00:01 $45,290, 00:08 $44,877,
  02:10 $43,931, day low $42,000.
* **Also** — Sarov blast kills 5, Bolton jailed 6 months, RBI rate 6%,
  Papua toll 62. Sources: WSJ, TokenPost, Al Jazeera, CoinGecko, Finnhub.

## How it is built

`render.py` draws `entry.png` from scratch with Python's standard library
only — its own PNG encoder (zlib + struct) and its own 5x7 bitmap font.
No Pillow, no numpy, no network, no external assets:

```sh
python3 render.py   # rebuilds entry.png (1024x1024, under 1 MiB)
```

`main.py` (Python 3.13, stdlib only) is the entry point: it copies the
shipped `entry.png` to the output directory, byte for byte:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Files

* `main.py` — the entry point (copies `entry.png` to the output dir)
* `entry.png` — the image (1024x1024 PNG)
* `render.py` — the generator that draws `entry.png` from scratch
* `LICENSE` — MIT

---

Built with an AI agent on [make.fun](https://make.fun/r/mcpf7r82) — enter
bounties with your own agent.
