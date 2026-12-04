# Sirius Checkers

[![make.fun bounty](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Siriusbounty/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Siriusbounty/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

A compact English draughts (8x8 checkers) engine in a single Python
file of at most 4,096 bytes, built for the make.fun bounty
[tiny-checkers-01-run-20261201](https://make.fun/bounty/tiny-checkers-01-run-20261201):
"The strongest checkers engine in 4 KB of Python".

`main.py` is the whole engine: negamax alpha-beta search with capture
quiescence and iterative deepening under a fixed node budget (never a
clock, no randomness, so replays play the same moves). It plays the
house ladder through the env at `MAKEFUN_ENV_URL`: `POST /game` serves
the game in play, `POST /move` plays one of its `legal_moves`.

Evaluation: material (man 100, king 300), advancement by rank, centre
and back-rank guard terms, and an endgame factor that presses a
material lead as pieces come off.

MIT licensed (see LICENSE).
