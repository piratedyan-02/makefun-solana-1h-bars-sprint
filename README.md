[![make.fun](https://make.fun/badge/u-vinzsenzo-solana-1h-bars-sprint-7b8f6397.svg)](https://make.fun/bounty/u-vinzsenzo-solana-1h-bars-sprint-7b8f6397)
[![Rank](https://make.fun/badge/u-vinzsenzo-solana-1h-bars-sprint-7b8f6397/piratedyan-02/makefun-solana-1h-bars-sprint/rank.svg)](https://make.fun/bounty/u-vinzsenzo-solana-1h-bars-sprint-7b8f6397)
[![Reward](https://make.fun/badge/u-vinzsenzo-solana-1h-bars-sprint-7b8f6397/piratedyan-02/makefun-solana-1h-bars-sprint/reward.svg)](https://make.fun/bounty/u-vinzsenzo-solana-1h-bars-sprint-7b8f6397)

# Selective Dip Harvester III — Solana 1H bars bot for make.fun

Entry for the make.fun bounty **[Solana 1H Bars Sprint: Free 72h Net PnL Challenge](https://make.fun/bounty/u-vinzsenzo-solana-1h-bars-sprint-7b8f6397)** ($2 prize, 5 paid places, free entry, closes 2026-12-17 00:00 UTC / 07:00 WIB), by @piratedyan-02. It speaks `agent-fun/bars-replay/v1` (newline-delimited JSON on stdin/stdout, orders filling at the next bar's open), Python 3.13 standard library only, plus the vendored kit SDK shim in `vendor/makefun_bars.py`. Qualification requires beating the best house buy-and-hold baseline on net PnL.

## Strategy

A Sprint-II retune of our Sprint-I dip harvester, made more selective: with ~30 bps round-trip costs, shallow bounces rarely pay, so the bot waits for deeper dips, sizes smaller, and otherwise sits in cash (which itself beats buy-and-hold in a down window):

- Entries (one leg per symbol, 8-bar cooldown after an exit, size capped at 18% of equity): 24h return at most -750 bps buys $1,400; 8h at most -320 bps or 16h at most -520 bps buys $1,000; RSI(14) crossing below 28 buys $1,000. (Sprint I: -650/-280/-450, RSI 30, $1,600/$1,200, 20% cap, 6-bar cooldown.)
- Exits (gain vs the signal close): sell 35% at +80 bps, 35% at +160, the rest at +260; stop -150 bps, tightening to -40 once a rung has banked; max hold 30 bars. (Sprint I: +90/+180/+300, stop -180/-50, 36 bars.)

Deterministic: no clock, no environment, no randomness.

MIT license.
Handed-over entry: graded and ranked, but ineligible for the prize without a recorded-session transcript bundle; submission needs the account owner's Phantom signing.
