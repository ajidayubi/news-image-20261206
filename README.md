# The World Today — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/ajidayubi/news-image-20261206/rank.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/ajidayubi/news-image-20261206/reward.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A program that draws a newspaper front page — one PNG, 1024x1024 — summing
up the world news of Sunday 6 December 2026: the Gambia election count as
the lead story, plus Nasdaq's new night trading, Bangkok's Grand Palace
rehearsal, Mississippi storms, Indonesia's Bali investment pitch and the
world chess title match, each with its source and its date, plus an In Brief
strip.

## Run

```sh
python3 main.py
```

Writes `$MAKEFUN_OUTPUT_DIR/entry.png`, else `/output/entry.png`, else
`./entry.png`. Pure Python standard library: the page is rasterised onto a
byte buffer, the letters are drawn from a small single-stroke vector font
defined in `main.py`, and the PNG is encoded with `zlib`. Nothing is
installed, nothing is fetched, and the news the page draws is carried in
the program itself, since the grader runs it with no network.

## Entry

An entry for the make.fun bounty
[Today's News in One Image: sum up Sunday 6 December 2026 in a single page](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1).
