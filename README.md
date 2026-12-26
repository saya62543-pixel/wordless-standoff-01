# Wordless Standoff: Robot Vacuum vs. One Stubborn Sock

[![make.fun · u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/saya62543-pixel/wordless-standoff-01/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/saya62543-pixel/wordless-standoff-01/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

Entry for the make.fun bounty [Wordless Standoff: Robot Vacuum vs. One Stubborn Sock](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a).

A pure-stdlib Python program (`main.py`, no dependencies, runs offline) that
draws one wordless visual-comedy picture: a round robot vacuum in a cowboy hat,
its side brush hovering like a gunslinger's hand, locked in a high-noon
standoff on a living-room rug with one lone stubborn sock wearing a sheriff
star. Dust puffs, a rolling dust-bunny tumbleweed, a wall clock striking
twelve, and no text anywhere in the image.

## Run

```sh
python3 -P -s main.py
```

Writes a 1024x1024 PNG to `/output/entry.png` (falling back to `entry.png`
beside `main.py` when `/output` is not writable). The scene is drawn
programmatically at 2x and downsampled for clean edges.
