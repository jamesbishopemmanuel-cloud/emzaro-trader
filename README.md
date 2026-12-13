# EMZARO Trader — Paper Trading Lab

A responsive browser-based paper-trading simulator and a Python command-line backtester. The website runs locally in the browser and can be published free with GitHub Pages.

## Website

After GitHub Pages is enabled with **Settings → Pages → Build and deployment → Source: GitHub Actions**, the workflow in `.github/workflows/pages.yml` publishes the root `index.html` whenever changes are pushed to `main`.

The website includes:
- Forex market terminal with daily OHLC history for EUR/USD, GBP/USD, USD/JPY, USD/CHF, AUD/USD, USD/CAD, NZD/USD and EUR/GBP. GitHub Actions fetches a static snapshot every 30 minutes and on website updates.
- Gemini AI analysis of the latest fetched candles, returning a constrained BUY/SELL/HOLD educational signal and a short explanation.
- A browser-local virtual portfolio where you can manually apply a Gemini signal as a simulated trade; BUY uses up to 10% of virtual cash and SELL closes that symbol's virtual holding.
- Responsive dashboard with virtual portfolio, hypothetical return, drawdown, and transaction metrics.
- FX technical study: daily closing-price chart, RSI(14), SMA(20/50), MACD(12,26,9), Bollinger Bands, daily percentage moves, a simple relative currency-strength estimate, and UTC session status.
- Moving-average crossover simulation with adjustable fast/slow windows and simulated fees.
- Synthetic sample prices and CSV import (`Date,Close` columns).
- Performance chart and simulated trade log.
- The browser does not receive either API key. Add `TWELVE_DATA_API_KEY` and `GEMINI_API_KEY` under **Settings → Secrets and variables → Actions**. Gemini analysis is generated in GitHub Actions and published as part of the public static market snapshot; never put either key in website JavaScript. GitHub Actions uses it to generate `market-data.json`; the published site displays that snapshot. The schedule runs twice per hour, subject to Twelve Data plan limits. The FX terminal currently uses daily candles; it does not claim tick-by-tick prices or intraday multi-timeframe coverage.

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

**Paper trading only.** Gemini signals are experimental model output, may be incorrect, and are not financial advice. The website only records manual simulated trades in browser-local storage. This project does not connect to a broker or exchange and cannot place live orders, access wallets, deposit or withdraw funds, or manage real money. The built-in prices are synthetic sample data, not live quotes or trading signals. Results are hypothetical and do not predict future performance.

The model omits spreads, slippage, taxes, liquidity constraints, outages, and other real-world execution effects. Use this project for software learning and financial education, not as investment advice.
