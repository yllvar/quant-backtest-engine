"""
<Strategy name> (<Author, Year>).
<One-line rule: signal, sizing, rebalance.>

Guide: <path to guide page>
"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
from qtlib import base_args, load_prices, backtest, report, maybe_plot


def main():
    p = base_args(__doc__.splitlines()[1], ["SPY"], start="2008-01-01")
    p.add_argument("--lookback", type=int, default=252)
    a = p.parse_args()
    px = load_prices(a.tickers, a.start, a.end, a.synthetic)
    # signal: target weights from PAST data only (weights[t] earns returns from t+1)
    signal = (px > px.rolling(a.lookback).mean()).astype(float)
    w = (signal / px.shape[1]).fillna(0)
    res = backtest(px, w, a.cost_bps)  # lag=1 default; costs on every trade
    report(res, "my strategy", px.pct_change().mean(axis=1))
    maybe_plot(res, "my strategy", a.plot, px.pct_change().mean(axis=1))


if __name__ == "__main__":
    main()
