---
name: quant-backtest-engine
description: Build daily-bar backtests on the bundled qtlib engine — load adjusted prices (Yahoo or offline synthetic), turn target weights into next-bar returns with turnover costs, and report net/gross full-sample and hold-out stats. Use when scaffolding a new backtest script, wiring qtlib's load_prices/backtest/report flow, or picking engine parameters (cost-bps, lag, rebalance).
license: MIT (code) / CC BY 4.0 (prose) — see LICENSE
---

# Quant backtest engine (qtlib)

## When to use / when not

- Use when: creating or modifying a Python backtest that should run on the qtlib helpers in `scripts/qtlib.py`.
- Do not use for: auditing whether a finished backtest is honest (use `honest-backtest`); intraday/tick strategies (the daily engine cannot fill those honestly); choosing a specific strategy's signal (use the matching strategy skill).

## Engine contract (do not reinvent)

```python
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from qtlib import base_args, load_prices, backtest, report, maybe_plot
p = base_args(__doc__.splitlines()[1], ["SPY"], start="2008-01-01")
a = p.parse_args()
px = load_prices(a.tickers, a.start, a.end, a.synthetic)   # with_open=True -> (close, open)
res = backtest(px, weights, a.cost_bps)                    # lag=1: next-bar execution
report(res, "my strategy", benchmark_series)               # net/gross x full + last-30% hold-out
maybe_plot(res, "my strategy", a.plot, benchmark_series)
```

Helpers: `rebalance_monthly`, `rank_long_short`/`rank_long_only`, `stats`, `month_ends`, `synthetic_prices`.

## Workflow

1. Copy `assets/strategy-template.py` beside `scripts/qtlib.py`; keep the docstring line 2 as the CLI description (`base_args(__doc__.splitlines()[1], ...)`).
2. Add strategy-specific flags after `base_args` (it already provides `--tickers --start --end --cost-bps --synthetic --plot`).
3. Signal = target weights from **past data only**; clip/rebalance as the strategy requires; `fillna(0)`.
4. Run `--synthetic` first (offline; a brilliant result on noise means leakage), then real data (needs `yfinance` + internet). `pip install -r scripts/requirements.txt`.
5. Report with `report()` — never bypass it to show only gross or only in-sample numbers.

## Known exceptions to preserve

- Crypto: default cost 20 bps, volatility annualised with `sqrt(365)`.
- Overnight-vs-intraday decomposition: `with_open=True` + `stats()` only, before costs — by design, not a backtest.

## Worked example

Run the bundled template offline first: `python strategy-template.py --synthetic` prints the standard table (net/gross x full/last-30% hold-out, CAGR/vol/Sharpe/maxDD/turnover) — on random data the strategy must NOT look brilliant; if it does, you have leakage.

## Decision table

| Situation | Action |
|---|---|
| Request matches this skill's description | Follow the workflow above |
| Request fits a sibling skill better | Route there (see *When to use / when not*) |
| Run under `--synthetic` looks brilliant | Leakage/bug hunt before any real-data claim |
| Inputs missing (market, size, dates) | Ask one question; otherwise use stated defaults and say so |

## Failure modes

Using same-bar fills; reporting gross-only or in-sample-only; fitted (non-round) parameters; skipping the --synthetic sanity run.

## Troubleshooting

- **`ModuleNotFoundError: qtlib`** — run scripts from this repo (`python scripts/<name>.py ...`); qtlib is vendored beside them.
- **`No data downloaded`** — check tickers/internet, or run `--synthetic` offline.
- **Brilliant results on `--synthetic`** — that's leakage, not edge: hunt same-bar fills/full-sample stats before trusting real-data output.
- **NaN/empty early rows** — expected: long lookbacks need a burn-in period.
- **`--plot` PNGs** are written to your current directory.

## References (read only what the task needs)

- `scripts/qtlib.py` — the engine source; read the function you are about to call.
- `references/glossary.md` — plain-English terms, when present.

## Scripts

- `scripts/qtlib.py` (vendored, pinned in `.factory.lock.json`) — `load_prices`, `backtest`, `report`, `stats`, ranking/rebalance helpers, `maybe_plot`.
