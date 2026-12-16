"""Selective Dip Harvester II: Solana hourly bars (bars-replay/v1).

Sprint-II retune of our Sprint-I dip bot: entries are deeper and smaller
(24h -750 / 8h -320 / 16h -520 bps, RSI crossing below 28; $1,400/$1,000,
18% equity cap), the profit ladder is tighter (+80/+160/+260 bps), the
stop is -150 bps (-40 once a rung banks), max hold 30 bars, 8-bar
cooldown. Rationale: with ~30 bps round-trip costs and a house
buy-and-hold baseline to beat, fewer, deeper dips in cash otherwise
preserve capital better than chasing shallow bounces.
Deterministic: no clock, no environment, no randomness.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

closes = {}
legs = {}
cooldown_until = {}
quote_scale = 6


def ret_bps(hist, n):
    if len(hist) <= n or hist[-1 - n] <= 0:
        return None
    return (hist[-1] / hist[-1 - n] - 1.0) * 10000.0


def rsi(hist, n=14):
    if len(hist) <= n:
        return None
    gains = losses = 0.0
    for i in range(len(hist) - n, len(hist)):
        d = hist[i] - hist[i - 1]
        if d > 0:
            gains += d
        else:
            losses -= d
    if losses == 0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + gains / losses)


def on_hello(state):
    global quote_scale
    quote_scale = state.hello["capital"]["quote_scale"]


def on_batch(state, batch):
    for bar in batch["bars"]:
        sym = bar["symbol"]
        scale = state.symbols[sym]["price_scale"]
        closes.setdefault(sym, []).append(int(bar["c"]) / 10 ** scale)
    if state.warming_up:
        return []
    cash = state.cash / 10 ** quote_scale
    equity = state.equity / 10 ** quote_scale
    orders = []

    for sym in sorted(state.positions):
        hist = closes.get(sym) or []
        leg = legs.get(sym)
        if not hist or leg is None:
            continue
        gain = (hist[-1] / leg["fill"] - 1.0) * 10000.0
        age = state.seq - leg["seq"]
        frac = 0.0
        ladder = [(80, 0.35), (160, 0.35), (260, 1.0)]
        while leg["rungs"] < len(ladder) and gain >= ladder[leg["rungs"]][0]:
            frac = ladder[leg["rungs"]][1]
            leg["rungs"] += 1
            if frac >= 1.0:
                break
        stop = -40.0 if leg["rungs"] > 0 else -150.0
        if gain <= stop or age >= 30:
            frac = 1.0
        if frac > 0:
            qty = state.positions[sym].qty
            sell = qty if frac >= 1.0 else max(1, int(qty * frac))
            orders.append({"side": "sell", "symbol": sym, "qty": sell,
                           "max_slippage_bps": 300})
            if frac >= 1.0:
                legs.pop(sym, None)
                cooldown_until[sym] = state.seq + 8

    spent = 0.0
    for sym in sorted(closes):
        if sym in state.positions or sym in legs:
            continue
        if state.seq < cooldown_until.get(sym, -1):
            continue
        hist = closes[sym]
        if len(hist) < 25:
            continue
        r8, r16, r24 = ret_bps(hist, 8), ret_bps(hist, 16), ret_bps(hist, 24)
        r, r_prev = rsi(hist), rsi(hist[:-1])
        size = 0.0
        if r24 is not None and r24 <= -750:
            size = 1400.0
        elif (r8 is not None and r8 <= -320) or (r16 is not None and r16 <= -520):
            size = 1000.0
        elif r is not None and r_prev is not None and r_prev >= 28 > r:
            size = 1000.0
        if size <= 0:
            continue
        size = min(size, 0.18 * equity, cash - spent - 50.0)
        if size < 100.0:
            continue
        orders.append({"side": "buy", "symbol": sym,
                       "notional_quote_units": int(size * 10 ** quote_scale),
                       "max_slippage_bps": 300})
        legs[sym] = {"seq": state.seq, "fill": hist[-1], "rungs": 0}
        spent += size
        if len(orders) >= 14:
            break
    return orders[:16]


makefun_bars.run(on_batch, on_hello=on_hello)
