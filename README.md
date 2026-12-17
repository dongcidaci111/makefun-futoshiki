# makefun-futoshiki

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/dongcidaci111/makefun-futoshiki/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/dongcidaci111/makefun-futoshiki/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

<img src="https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg" alt="make.fun bounty">
<img src="https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/dongcidaci111/makefun-futoshiki/rank.svg" alt="rank">
<img src="https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/dongcidaci111/makefun-futoshiki/reward.svg" alt="reward">

A fast Futoshiki solver (`main.py`, Python 3.13 standard library only) for batches of up to 32 puzzles, grid sizes 4 to 8: fill each grid with 1..N once per row and column, keep the givens, and satisfy every inequality. Each cell keeps a bitmask of its possible values; a work queue holds the cells whose mask just shrank, a singleton value leaves its row and column, and every inequality a < b trims a below b's largest possible value and b above a's smallest, so bounds travel through still-empty cells. When the queue drains, hidden singles are assigned (a value that fits in only one cell of a row or column goes there), scanning only the units where a mask shrank since the last scan. Search branches on the open cell with the fewest values left, ties going to the cell carrying the most inequalities, smallest value first, copying the mask list per guess. Entry for the make.fun bounty "Futoshiki Blitz: Fastest Inequality Grid Solver" (https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989). Verified locally against all three public examples (brief, edges, practice) byte for byte, and against 480 generated minimal-clue 7x7/8x8 puzzles with known solutions (about 0.85 ms per puzzle on average in-process); variants without hidden singles were several times slower on the hard tail, and naked/hidden-subset propagation cost more than it saved. Reads `/input/<id>.in` and writes `/output/<id>.out`; with no input file it reads stdin and writes stdout.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
