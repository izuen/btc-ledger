"""BTC Ledger bot: ride alt/BTC uptrends, cut losses with a trailing stop.

Reads one JSON candle line per asset (ETH, SOL, RAY, quoted in pBTC)
on stdin and answers each line with exactly one decision line:
{"action": "hold"}, {"action": "buy", "pct": N} or
{"action": "sell", "pct": 100}.

Plan, per asset, all deterministic (no randomness, no network):
  * Start fully invested: buy about a third of total holdings in each
    asset on the first step, so an uptrend is captured from the start.
  * While in, track the highest close since entry. Sell everything
    when the close falls 5% below that peak. A 5% stop is wide enough
    to survive normal 15-minute chop (which whipsawed tighter stops
    in backtests) but still caps the drawdown the score punishes.
  * While out, re-enter only on strength: the 12-candle return above
    +1% and the close above its 32-candle EMA.
  * No new buys in the last 8 steps: a late buy would mostly pay
    fees to be liquidated at the end.

The bot keeps its own ledger (cash plus positions, fills at the next
candle's open with the 0.3% fee) so its buy size never asks for more
cash than it holds. All money math is integer pBTC.
"""

import json
import sys

ASSETS = ("ETH", "SOL", "RAY")
START_PBTC = 1_000_000_000_000
FEE_NUM = 9970  # keep 99.7% after the 0.3% fee
FEE_DEN = 10000
SCALE = 10 ** 12
STOP_DROP = 0.05        # sell when close is 5% under the peak since entry
BUY_SHARE = 33          # percent of total holdings per entry
MIN_PCT = 20            # the engine rejects buys under 20%
REENTRY_BARS = 12
REENTRY_GAIN = 0.01     # 12-candle return above +1% to re-enter
EMA_BARS = 32
NO_BUY_AFTER_STEP = 280
TOTAL_STEPS = 288


def ema_update(prev, price, bars):
    k = 2.0 / (bars + 1)
    return price * k + prev * (1.0 - k)


class Book:
    """One asset's price memory and position."""

    def __init__(self):
        self.closes = []
        self.ema = None
        self.peak = 0
        self.qty_pico = 0  # position in 10^-12 units

    def note_close(self, close):
        self.closes.append(close)
        if self.ema is None:
            self.ema = float(close)
        else:
            self.ema = ema_update(self.ema, close, EMA_BARS)
        if self.qty_pico > 0 and close > self.peak:
            self.peak = close

    def momentum(self):
        if len(self.closes) <= REENTRY_BARS:
            return -1.0
        return self.closes[-1] / self.closes[-1 - REENTRY_BARS] - 1.0


def main():
    cash = START_PBTC  # pBTC
    books = {a: Book() for a in ASSETS}
    pending = {}       # asset -> ("buy", spend_pbtc) | ("sell",)
    seen_times = set()

    def total_holdings():
        total = cash
        for asset in ASSETS:
            book = books[asset]
            if book.qty_pico and book.closes:
                total += book.qty_pico * book.closes[-1] // SCALE
        return total

    out = sys.stdout
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
            asset = msg["asset"]
            close = int(msg["close"])
            open_px = int(msg["open"])
            stamp = msg["t"]
        except (ValueError, KeyError, TypeError):
            out.write('{"action":"hold"}\n')
            out.flush()
            continue
        if asset not in books:
            out.write('{"action":"hold"}\n')
            out.flush()
            continue

        seen_times.add(stamp)
        step = len(seen_times) - 1
        book = books[asset]

        # A pending order from the previous step fills at this open.
        if asset in pending:
            kind, value = pending.pop(asset)
            if kind == "buy":
                bought = value * FEE_NUM // FEE_DEN * SCALE // open_px
                book.qty_pico += bought
                cash -= value
                book.peak = close
            else:
                cash += book.qty_pico * open_px // SCALE * FEE_NUM // FEE_DEN
                book.qty_pico = 0
                book.peak = 0

        book.note_close(close)

        decision = {"action": "hold"}
        if book.qty_pico > 0:
            if close < book.peak * (1.0 - STOP_DROP):
                pending[asset] = ("sell", 0)
                decision = {"action": "sell", "pct": 100}
        else:
            want_in = False
            if step == 0:
                want_in = True
            elif step < NO_BUY_AFTER_STEP:
                if book.momentum() > REENTRY_GAIN and close > book.ema:
                    want_in = True
            if want_in:
                holdings = total_holdings()
                reserved = sum(v for k, v in pending.values() if k == "buy")
                free_cash = cash - reserved
                afford = free_cash * 100 // holdings if holdings else 0
                pct = min(BUY_SHARE, afford)
                if pct >= MIN_PCT:
                    spend = holdings * pct // 100
                    pending[asset] = ("buy", spend)
                    decision = {"action": "buy", "pct": pct}

        out.write(json.dumps(decision, separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
