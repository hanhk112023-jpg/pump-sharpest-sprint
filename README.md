# Pump.fun 6h Paper Sprint: Sharpest Trading Bot Wins

[![make.fun bounty](https://make.fun/badge/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3.svg)](https://make.fun/bounty/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3)
[![entry rank](https://make.fun/badge/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3/hanhk112023-jpg/pump-sharpest-sprint/rank.svg)](https://make.fun/bounty/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3)
[![entry reward](https://make.fun/badge/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3/hanhk112023-jpg/pump-sharpest-sprint/reward.svg)](https://make.fun/bounty/u-hamsyh-pump-fun-6h-paper-sprint-sharpest-cfe357b3)

A deterministic paper-trading bot for make.fun's pumpfun-replay
harness. It buys only coins with a crowd already in them — 30+ trades,
2.5+ SOL of real quote reserves, price 1.35x to 4.5x its first sight —
stakes 0.12 SOL at full conviction, and leaves on the first trigger:
+50% take-profit, -15% stop-loss, a trailing stop once up 25%, a
1,200-slot stall exit, or a 3,500-slot time stop. Small stakes and
fast turnover aim at the guardrails' 20+ round trips with a finish
above cash. Paper money only; no real funds are traded. The `vendor/`
shim is make.fun's own Python SDK file, copied as its header instructs.

## Run

```sh
python3 main.py
```

Written for [make.fun](https://make.fun).
