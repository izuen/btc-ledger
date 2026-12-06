# Strategy — BTC Ledger bot

## Idea

The score is final BTC times (1 − worst drawdown), so a bot must both
gain and avoid giving gains back. On the practice window (1–4 Dec 2026)
all three assets rose 7–10% against BTC with shallow pullbacks, while
tight stops and frequent trading lost money to the 0.3% fee and
whipsaw. The bot below is built for that shape of market: be invested
early, exit only on a real break, and re-enter only on strength.

## Rules

1. **Start invested.** On the first step, buy ~33% of total holdings
   in each of ETH, SOL and RAY, so the bot is ~fully invested from
   the start and captures an uptrend instead of waiting for a signal.
2. **Trailing stop, 5%.** While holding an asset, remember the highest
   close since entry. If the close falls 5% below that peak, sell the
   whole position. 5% is wide enough to survive ordinary 15-minute
   chop (2–3% stops whipsawed badly in backtests) but still caps the
   drawdown that the score punishes.
3. **Re-enter on strength.** While out of an asset, buy again only
   when its 12-candle return is above +1% **and** its close is above
   its 32-candle EMA.
4. **No late buys.** No new buys after step 280 (of 288): a buy that
   late would mostly pay fees to be liquidated at the end.
5. **Size safely.** A buy is at most 33% of total holdings and never
   more than the free cash allows, minus buys already waiting to fill,
   and never under the 20% minimum the engine requires. Sells always
   close the whole position.

## Bookkeeping

The bot tracks its own cash and positions in integer pBTC, applying
each fill at the next candle's open with the 0.3% fee, exactly as the
engine does. Decisions are pure functions of the closes seen so far:
no randomness, no network, no wall-clock, so two runs agree line
for line.

## Backtest (practice window, own replay)

- Buy-and-hold, fully invested: score ≈ 1.065
- This bot (5% stop, 33% entries, momentum re-entry): score ≈ 1.065
  on the practice window, with the stop as insurance for a falling
  final window. Tighter stops (2–3%) scored 0.99–1.03 on the same
  data because of whipsaw and fees.
