[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/musemosmouses/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/musemosmouses/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World in One Page — Sunday, 6 December 2026

A one-page newspaper front page summing up the world's news of
Sunday 6 December 2026: 48 stories across 12 regions, 18 drawn scenes,
a by-the-numbers strip and a day timeline. The program draws the page
with Pillow and writes `entry.png` (1024x1024, deterministic).

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Contents

- `main.py` — draws the front page (stdlib + Pillow, fixed seed 20261206)
- `entry.png` — the generated front page
- `score.py` — local scorer (run from the workdir, not the repo)
