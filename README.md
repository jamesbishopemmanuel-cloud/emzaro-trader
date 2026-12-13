# EMZARO Trader — Paper Trading Lab

A responsive browser-based paper-trading simulator and a Python command-line backtester. The website runs locally in the browser and can be published free with GitHub Pages.

## Website

After GitHub Pages is enabled with **Settings → Pages → Build and deployment → Source: GitHub Actions**, the workflow in `.github/workflows/pages.yml` publishes the root `index.html` whenever changes are pushed to `main`.

The website includes:
- Twelve Data market watch with recent daily OHLC rows for EUR/USD, BTC/USD and AAPL. GitHub Actions fetches a static snapshot every 30 minutes and on website updates.
- Responsive dashboard with virtual portfolio, hypothetical return, drawdown, and transaction metrics.
- Moving-average crossover simulation with adjustable fast/slow windows and simulated fees.
- Synthetic sample prices and CSV import (`Date,Close` columns).
- Performance chart and simulated trade log.
- The browser does not receive the Twelve Data key. Add `TWELVE_DATA_API_KEY` under **Settings → Secrets and variables → Actions**. GitHub Actions uses it to generate `market-data.json`; the published site displays that snapshot. The schedule runs twice per hour, subject to Twelve Data plan limits.

## Run the Python simulator

Requires Python 3.10+; no third-party dependencies:

```bash
python paper_bot.py --data data/sample_prices.csv
python -m unittest -v
```

Optional settings:

```bash
python paper_bot.py --data data/sample_prices.csv --cash 10000 --fast 3 --slow 6 --fee 0.001
```

## Strategy

- Buy when the fast moving average crosses above the slow moving average.
- Sell when the fast moving average crosses below the slow moving average.
- Simulated fills occur at the next data row's close.
- Entries are capped at 25% of current virtual equity.
- No borrowing or short selling.

## Safety and limitations

**Paper trading only.** This project does not connect to a broker or exchange and cannot place live orders, access wallets, deposit or withdraw funds, or manage real money. The built-in prices are synthetic sample data, not live quotes or trading signals. Results are hypothetical and do not predict future performance.

The model omits spreads, slippage, taxes, liquidity constraints, outages, and other real-world execution effects. Use this project for software learning and financial education, not as investment advice.
