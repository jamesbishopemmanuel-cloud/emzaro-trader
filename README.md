# EMZARO Trader — Paper Trading Bot

An educational, local-only trading simulator. It runs a simple moving-average crossover experiment against a CSV of historical/sample closing prices and reports hypothetical results.

## Safety and scope

- **Paper trading only:** no broker, exchange, wallet, deposits, withdrawals, API keys, or live order execution.
- Results are hypothetical and do not predict future performance.
- The included prices are synthetic sample data, not live market quotes or trading signals.
- This is a coding/financial-literacy project, not investment advice.

## Requirements

- Python 3.10+
- No third-party packages required

## Run

```bash
python paper_bot.py --data data/sample_prices.csv
```

Optional settings:

```bash
python paper_bot.py --data data/sample_prices.csv --cash 10000 --fast 3 --slow 6 --fee 0.001
```

The simulator uses a long-only moving-average crossover:
- Buy when the fast average crosses above the slow average.
- Sell when the fast average crosses below the slow average.
- Signals are calculated from a completed row and filled at the **next row's close** to avoid same-row look-ahead.
- Each entry uses at most 25% of current equity; no borrowing or short selling is allowed.
- A fee is applied to each simulated transaction.

## Input CSV

The CSV must contain columns named `Date` and `Close`. Dates should be in ascending order and prices must be positive numbers.

## Important limitations

This basic model omits spreads, slippage, taxes, market impact, liquidity constraints, outages, and many real-world execution effects. A backtest can be misleading, especially on small or synthetic datasets. Do not use its output as a reason to risk real money.
