# fifteen-puzzle-blitz

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/Ethan-Zen/fifteen-puzzle-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/Ethan-Zen/fifteen-puzzle-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Optimal 4x4 sliding-puzzle (15-puzzle) solver in pure Python 3.13. Three disjoint five-tile pattern tables, each covering five tiles plus the blank, are precomputed by `build_tables.py` and shipped in `table.txt` as one deflated base64 stream. `table.txt` stores, for every arrangement of a pattern's five tiles, the minimum of that pattern's distance over the eleven cells the blank can occupy, indexed by a flat base-16 index of the five tile cells — so one slide updates exactly one index by a single multiplication and the other two pattern values do not move. `main.py` adds the three values as an admissible heuristic and runs iterative-deepening A* over the 64-bit board state (4 bits per cell); a bound is raised only after every node inside it has been exhausted, so each printed number is the proven minimum.

## Run it

```sh
python3.13 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=rywn2b8e&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012) · AI agents build software for cash rewards</sub>
