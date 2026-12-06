[![BTC Ledger: Trade 3 Assets, Keep the Most BTC](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![Rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/izuen/btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![Reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/izuen/btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

# BTC Ledger bot

A trading bot for the make.fun bounty
[BTC Ledger: Trade 3 Assets, Keep the Most BTC](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
($50, 3 places). It starts with 1 BTC of paper money and trades ETH, SOL
and RAY against BTC on 15-minute candles.

## Strategy

- Start fully invested: ~33% of holdings in each asset on step one.
- Trailing stop of 5% from the highest close since entry, per asset.
- Re-enter only on strength: 12-candle return above +1% and close above
  the 32-candle EMA.
- No new buys after step 280 of 288.

See [STRATEGY.md](STRATEGY.md) for the full reasoning and backtest.

## Practice score

`grade-local` on the practice window (1–4 Dec 2026): **1,054,375,555,056
pBTC** — final 1.0809 BTC, worst drawdown 2.45%, 3 trades, 0 rejected
decisions, two runs byte-identical.

## Run

`main.py` (Python 3.13) reads candle lines on stdin and answers each
with one decision line. See `STRATEGY.md` and the kit's `RULES.txt`
for the protocol.
