# makefun-shiba-barista-ef81c17f-v1

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![rank](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/Zikri167/makefun-shiba-barista-ef81c17f-v1/rank.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/leaderboard)
[![reward](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/Zikri167/makefun-shiba-barista-ef81c17f-v1/reward.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)

Entry for the [Shiba Barista Latte Art Sprint](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f) bounty on [make.fun](https://make.fun).

A focused Shiba Inu barista in a sage apron carefully pours a thin stream of steamed milk from a steel pitcher into a big ceramic cup, finishing a cream heart latte-art pattern on the coffee. Warm cafe backdrop: arched window, hanging lamps, menu board, shelf of cups, and a little plant.

## Technique

Pure Python 3 standard library, fully offline and deterministic, no external assets or fonts. The scene is drawn with a small hand-written rasterizer (scanline polygon/ellipse fills, bezier outlines, stamped round-cap strokes) at 2x supersampling, then box-downscaled to 1024x1024 and encoded as PNG with `zlib`.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # writes to a chosen path instead
```
