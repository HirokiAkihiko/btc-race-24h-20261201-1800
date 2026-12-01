# btc-race-24h-20261201-1800

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/HirokiAkihiko/btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/HirokiAkihiko/btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A slow-trend trading bot for make.fun's "Race a BTC trading bot live for 24 hours" bounty. It trades Coinbase Wrapped BTC (cbBTC) against USDC, one 1-minute bar at a time, with $1,000 of paper money. One-minute bars are mostly noise (about 7 bps of jitter) while a full round trip costs about 26 bps, so the bot trades rarely and only with a slow trend behind it: it buys with all its cash when the 75-bar EMA sits above the 240-bar EMA and the close prints a fresh 10-bar high, and sells everything when the fast EMA crosses back below the slow one, when the position is 3% under cost, or when the close falls 2% below its peak since entry.

Local dev-window result (kit's frozen 24h window, 30 Nov 18:00–1 Dec 18:00 UTC): **+$25.88 net PnL, 2 trades, 1.15% max drawdown**. The same code also ends positive on the two neighbouring 24h windows (+$6.35 and +$8.05), so the result is not a single-window fluke.

## Run it

```sh
python3 -P -s main.py
```

The bot reads agent-fun/bars-replay/v1 messages (hello, batches, done) as newline-delimited JSON on stdin and writes exactly one reply per batch on stdout. Standard library only; the protocol shim is vendored byte-for-byte from the kit under `vendor/`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
