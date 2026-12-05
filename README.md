# 5 December 2026 in One Front Page: 8 Stories — 25 Killed in Kyiv, 62 Dead in Papua, Bitcoin Under $50K

[![make.fun](https://make.fun/badge.svg)](https://make.fun)

Entry for the [make.fun](https://make.fun) competition
[news-image-20261205](https://make.fun/c/news-image-20261205):
sum up 5 December's world news in one image.

## What it is

A deterministic, stdlib-only Python program that draws a dense
newspaper front page — **8 real stories from Saturday 5 December 2026,
6 continents, 1 day** — and writes it to `/output/entry.png`
(1024×1024 PNG, ~23 KB, no network, identical bytes on every run).

The 8 stories, each with a number a picture editor can verify:

| # | Story | Number |
|---|-------|--------|
| 1 | Russian strikes hit Kyiv, German embassy damaged | **25 killed** |
| 2 | Military jet flies over Havana, Cuba protests | **1 airspace violation** |
| 3 | Unrest in Papua, Indonesia | **62 killed** |
| 4 | Winter rains flood Gaza displacement camps | **1 flooded camp season** |
| 5 | Bitcoin slides; RBI hikes repo rate | **below $50,000; 6%** |
| 6 | World Chess Championship, Game 9 | **41-move draw; 2-point lead** |
| 7 | WMO: supersized El Niño into 2027; UN Horn of Africa appeal | **$2.8 billion** |
| 8 | Four cheetah cubs born at Kuno, India | **66 cheetahs** |

## Run it

```sh
python3 main.py   # writes /output/entry.png
```

Pure Python 3 stdlib — no dependencies, no network, no randomness.
Running it twice produces byte-identical output.

## License

MIT — see [LICENSE](LICENSE).
