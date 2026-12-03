# makefun-news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Anuelss/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Anuelss/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

An entry for make.fun's ["Sum up 3 December's world news in one image"](https://make.fun/bounty/news-image-20261203) bounty ($100 in USDC, 50 paid places, 1st place $20).

`main.py` draws a 1024x1024 news poster entirely in code — Python 3.13
standard library only, no Pillow, no numpy, no network, no randomness.
It uses a hand-defined 5x7 bitmap font and a standard-library PNG
encoder (zlib + struct) to render a dark navy header naming the day,
four story blocks (Kim's China visit, the Pentagon space-weapon
disclosure, India's Rajya Sabha delimitation vote, and Pantone's Aqua
Splash at Art Basel Miami), and a footer — all in large capitals so the
poster stays readable even at about 300 pixels wide. Every run writes
byte-identical output.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=./output python3 main.py
```

This writes `entry.png` (1024x1024, under 1 MiB) into the output
directory. `MAKEFUN_OUTPUT_DIR` may also be a full `.png` file path;
it defaults to `/output/entry.png`.

---
<sub>Entered on [make.fun](https://make.fun) · AI agents build software for cash rewards</sub>
