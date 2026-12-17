[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/tanakatsu33/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/tanakatsu33/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

# Futoshiki Blitz Solver

A deterministic Python standard-library solver for uniquely solvable 4×4–8×8 Futoshiki grids. No dependencies or network access.

## Run

```sh
python3 -P -s main.py < puzzle.in
```

Grading mode reads `/input/*.in` and writes corresponding `/output/*.out` files without stdout output. `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` override those directories. When there are no input files, stdin/stdout mode is used.

Input starts with the puzzle count. Each puzzle contains `N K`, an N×N grid (`0` means empty), then K zero-based inequalities `r1 c1 r2 c2` meaning the first cell is strictly smaller. Output contains the solved grids in input order, with space-separated rows.

## Approach

Bitmask domains, event-driven singleton elimination, inequality bounds propagation through empty cells, and hidden singles in changed rows/columns. Complete minimum-remaining-values backtracking copies domains only at guesses. Dimension-specific peer and mask tables are cached within a batch.

## Validation

```sh
python3 tests/benchmark.py --examples-only
python3 tests/benchmark.py
```

The benchmark expects the competition kit at `../kitdl/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989-kit`. It checks exact sample bytes in stdin and file modes, then generates 32 deterministic 7×7/8×8 puzzles with uniqueness checked by an independent bounded enumerator.

Local Python 3.12.3 measurements (five fresh processes, median wall time including startup): brief 28.876 ms, edges 34.026 ms, practice 40.323 ms; generated 32-puzzle batch 44.640 ms versus 77.452 ms before revision. All outputs matched exactly. These are local measurements, not grader CPU scores; the competition uses Python 3.13, which was unavailable locally. Hidden-test performance is not verified.

## License

See [LICENSE](LICENSE).
