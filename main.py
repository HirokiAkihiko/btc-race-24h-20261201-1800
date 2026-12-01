"""Slow-trend cbBTC bot for make.fun btc-race-24h-20261201-1800.

Idea: one-minute cbBTC bars are mostly noise (about 7 bps of jitter a
minute) while a full round trip costs about 26 bps in fees, slippage and
price impact, so any bot that trades every wiggle bleeds out. This bot
therefore trades rarely and only with a slow trend behind it:

- two exponential averages of the close, 75 bars and 240 bars;
- it buys, with all its cash, only when the fast average sits above the
  slow one and the close prints a fresh 10-bar high;
- it sells everything when the fast average crosses back below the slow
  one, when the position is 3% under its cost, or when the close falls
  2% below the highest close seen since the buy.

Everything is deterministic: the averages are seeded from the first
close, no clock, no randomness, no environment, no files, no network.
The bot speaks agent-fun/bars-replay/v1 through the kit's Python shim,
vendored byte-for-byte under vendor/.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"

FAST_LEN = 75
SLOW_LEN = 240
HIGH_BARS = 10
TRAIL_BPS = 200       # sell when the close is 2% under its peak since entry
STOP_BPS = 300        # sell when the position is 3% under its cost
MAX_SLIPPAGE_BPS = 300
MIN_BARS = SLOW_LEN + 3  # wait until the slow average has real history


class TrendBot:
    def __init__(self):
        self.closes = []
        self.fast = None
        self.slow = None
        self.prev_fast = None
        self.prev_slow = None
        self.peak_close = 0

    def _feed(self, close):
        self.closes.append(close)
        if self.fast is None:
            self.fast = float(close)
            self.slow = float(close)
            return
        self.prev_fast = self.fast
        self.prev_slow = self.slow
        self.fast = close * (2.0 / (FAST_LEN + 1)) + self.fast * (1.0 - 2.0 / (FAST_LEN + 1))
        self.slow = close * (2.0 / (SLOW_LEN + 1)) + self.slow * (1.0 - 2.0 / (SLOW_LEN + 1))

    def on_batch(self, state, batch):
        if state.warming_up:
            return []
        close = state.close(SYMBOL)
        if close is None:
            return []
        self._feed(close)
        holding = state.positions.get(SYMBOL)
        if holding is not None and holding.qty > 0:
            if self.peak_close == 0:
                # A new position first shows up a bar after its fill. Seed
                # the trailing peak at the average entry price, never below
                # it, so a fill that gaps down cannot arm the trail from a
                # trough the bot never actually traded at.
                info = state.symbols.get(SYMBOL)
                if info is not None:
                    scale = 10 ** (info["qty_scale"] + info["price_scale"] - state.hello["capital"]["quote_scale"])
                    entry_price = holding.cost * scale // holding.qty
                    self.peak_close = max(close, entry_price)
                else:
                    self.peak_close = close
            elif close > self.peak_close:
                self.peak_close = close
        elif holding is None or holding.qty == 0:
            self.peak_close = 0
        if len(self.closes) < MIN_BARS:
            return []
        if self.prev_fast is None or self.prev_slow is None:
            return []
        if holding is not None and holding.qty > 0:
            crossed_down = self.prev_fast >= self.prev_slow and self.fast < self.slow
            value = state.value(SYMBOL, holding.qty)
            under_cost = value < holding.cost and (holding.cost - value) * 10000 // holding.cost >= STOP_BPS
            trailed_off = self.peak_close > 0 and close * 10000 < self.peak_close * (10000 - TRAIL_BPS)
            if crossed_down or under_cost or trailed_off:
                return [{
                    "side": "sell",
                    "symbol": SYMBOL,
                    "qty": holding.qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                }]
            return []
        trend_up = self.fast > self.slow
        window = self.closes[-HIGH_BARS:]
        fresh_high = close >= max(window)
        if trend_up and fresh_high and state.cash >= 1000000:
            return [{
                "side": "buy",
                "symbol": SYMBOL,
                "notional_quote_units": state.cash,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            }]
        return []


BOT = TrendBot()
makefun_bars.run(BOT.on_batch)
