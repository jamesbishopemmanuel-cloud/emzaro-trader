#!/usr/bin/env python3
"""Educational paper-trading simulator. Never connects to a broker or exchange."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass
class Trade:
    side: str
    date: str
    price: float
    quantity: float
    fee: float
    cash_after: float


def load_prices(path: Path) -> list[tuple[str, float]]:
    rows: list[tuple[str, float]] = []
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not {"Date", "Close"}.issubset(reader.fieldnames):
            raise ValueError("CSV must contain Date and Close columns.")
        for line, row in enumerate(reader, start=2):
            try:
                price = float(row["Close"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Invalid Close value on CSV line {line}.") from exc
            if price <= 0:
                raise ValueError(f"Close must be positive on CSV line {line}.")
            rows.append((row["Date"], price))
    if len(rows) < 3:
        raise ValueError("At least three price rows are required.")
    return rows


def moving_average(values: list[float], window: int, end: int) -> float | None:
    if end + 1 < window:
        return None
    return sum(values[end - window + 1 : end + 1]) / window


def run_backtest(
    rows: Iterable[tuple[str, float]],
    starting_cash: float = 10_000.0,
    fast_window: int = 3,
    slow_window: int = 6,
    fee_rate: float = 0.001,
) -> dict:
    data = list(rows)
    if starting_cash <= 0:
        raise ValueError("Starting cash must be positive.")
    if fast_window < 1 or slow_window <= fast_window:
        raise ValueError("Windows must satisfy 1 <= fast < slow.")
    if not 0 <= fee_rate < 0.1:
        raise ValueError("Fee rate must be between 0 and 0.1.")

    dates = [item[0] for item in data]
    prices = [item[1] for item in data]
    cash = starting_cash
    quantity = 0.0
    trades: list[Trade] = []
    equity_curve: list[float] = [starting_cash]
    entry_price: float | None = None

    # A signal from row i is executed at the next row's close.
    for signal_index in range(1, len(data) - 1):
        fast_now = moving_average(prices, fast_window, signal_index)
        slow_now = moving_average(prices, slow_window, signal_index)
        fast_prev = moving_average(prices, fast_window, signal_index - 1)
        slow_prev = moving_average(prices, slow_window, signal_index - 1)
        if None in (fast_now, slow_now, fast_prev, slow_prev):
            continue

        crossed_up = fast_prev <= slow_prev and fast_now > slow_now
        crossed_down = fast_prev >= slow_prev and fast_now < slow_now
        fill_index = signal_index + 1
        fill_date, fill_price = dates[fill_index], prices[fill_index]

        if crossed_up and quantity == 0:
            # Limit exposure to 25% of current equity; never borrow.
            budget = min(cash, (cash + quantity * fill_price) * 0.25)
            fee = budget * fee_rate
            quantity = (budget - fee) / fill_price
            cash -= budget
            entry_price = fill_price
            trades.append(Trade("BUY", fill_date, fill_price, quantity, fee, cash))
        elif crossed_down and quantity > 0:
            gross = quantity * fill_price
            fee = gross * fee_rate
            cash += gross - fee
            trades.append(Trade("SELL", fill_date, fill_price, quantity, fee, cash))
            quantity = 0.0
            entry_price = None

        equity_curve.append(cash + quantity * fill_price)

    # Close any remaining simulated position at the final available close.
    final_date, final_price = dates[-1], prices[-1]
    if quantity > 0:
        gross = quantity * final_price
        fee = gross * fee_rate
        cash += gross - fee
        trades.append(Trade("SELL (FINAL)", final_date, final_price, quantity, fee, cash))
        quantity = 0.0
        entry_price = None

    final_equity = cash
    peak = starting_cash
    max_drawdown = 0.0
    for value in equity_curve + [final_equity]:
        peak = max(peak, value)
        if peak:
            max_drawdown = max(max_drawdown, (peak - value) / peak)

    return {
        "starting_cash": starting_cash,
        "final_equity": final_equity,
        "net_return_pct": (final_equity / starting_cash - 1) * 100,
        "max_drawdown_pct": max_drawdown * 100,
        "trades": trades,
        "equity_curve": equity_curve,
        "entry_price": entry_price,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a local paper-trading backtest (no real orders).")
    parser.add_argument("--data", type=Path, default=Path("data/sample_prices.csv"))
    parser.add_argument("--cash", type=float, default=10_000.0)
    parser.add_argument("--fast", type=int, default=3)
    parser.add_argument("--slow", type=int, default=6)
    parser.add_argument("--fee", type=float, default=0.001, help="Fee fraction per simulated transaction.")
    args = parser.parse_args()

    try:
        rows = load_prices(args.data)
        result = run_backtest(rows, args.cash, args.fast, args.slow, args.fee)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    print("\nEMZARO TRADER — PAPER SIMULATION")
    print("No real orders. No broker connection. Educational use only.\n")
    print(f"Starting virtual cash : {result['starting_cash']:,.2f}")
    print(f"Ending virtual equity : {result['final_equity']:,.2f}")
    print(f"Simulated return      : {result['net_return_pct']:.2f}%")
    print(f"Maximum drawdown      : {result['max_drawdown_pct']:.2f}%")
    print(f"Completed transactions: {len(result['trades'])}")
    print("\nTrade log")
    if not result["trades"]:
        print("No crossover trades were generated by this dataset.")
    for trade in result["trades"]:
        print(
            f"{trade.date}  {trade.side:11}  price={trade.price:10.2f}  "
            f"qty={trade.quantity:10.6f}  fee={trade.fee:8.2f}"
        )
    print("\nReminder: hypothetical backtests do not predict future results.")


if __name__ == "__main__":
    main()
