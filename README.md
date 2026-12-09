# knapsack

[![Bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/prastyairawan12-ux/knapsack/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/prastyairawan12-ux/knapsack/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in Python 3.13, standard library only. Built for the make.fun bounty [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).

## Run it

The program reads the batch from `/input/<id>.in` and writes one answer
line per case to `/output/<id>.out`:

```sh
python3 main.py
```

Input format: first line `T` (number of cases), then per case a line `N W`
followed by `N` lines `weight value`. Output: one line per case, the exact
maximum total value, in input order.

## Algorithm

Per case, with `n` = usable items (weight at most `W`, value above 0):

- If every usable item fits, the answer is their total value.
- Else a weight DP when `n * W` is small (C-speed `map`/`max` inner step,
  plus keeping only the best `W // w` items of each weight class).
- Else meet in the middle when `n <= 30` (subset sums, dominated pairs
  pruned, binary search).
- Else a value DP (minimum weight per value) when `n * total value` is
  small.
- A Pareto-frontier fallback covers any case meeting none of the above.

Parsing is a single fast `map(int, data.split())` pass; everything is
deterministic, with no randomness and no I/O besides the two files.
