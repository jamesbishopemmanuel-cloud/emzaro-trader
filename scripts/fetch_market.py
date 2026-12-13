#!/usr/bin/env python3
"""Fetch a small Twelve Data market snapshot for the static GitHub Pages site."""
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_KEY = os.environ.get("TWELVE_DATA_API_KEY", "").strip()
SYMBOLS = ["EUR/USD", "BTC/USD", "AAPL"]
OUT = Path("market-data.json")


def fetch(symbol):
    query = urllib.parse.urlencode({
        "symbol": symbol,
        "interval": "1day",
        "outputsize": "8",
        "apikey": API_KEY,
    })
    url = "https://api.twelvedata.com/time_series?" + query
    request = urllib.request.Request(url, headers={"User-Agent": "EMZARO-Trader/1.0"})
    with urllib.request.urlopen(request, timeout=25) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if payload.get("status") == "error" or "values" not in payload:
        raise RuntimeError(payload.get("message", "Twelve Data returned no values"))
    values = []
    for item in payload["values"]:
        values.append({
            "datetime": item.get("datetime", ""),
            "open": item.get("open", ""),
            "high": item.get("high", ""),
            "low": item.get("low", ""),
            "close": item.get("close", ""),
        })
    return {"symbol": symbol, "values": values, "latest": values[0] if values else None}


def main():
    result = {
        "provider": "Twelve Data",
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "items": [],
        "errors": [],
    }
    if not API_KEY:
        result["message"] = "TWELVE_DATA_API_KEY is not configured in GitHub Actions Secrets."
    else:
        for symbol in SYMBOLS:
            try:
                result["items"].append(fetch(symbol))
            except Exception as exc:
                result["errors"].append({"symbol": symbol, "message": str(exc)})
        if not result["items"]:
            result["message"] = "Twelve Data did not return market data. Check API key, plan limits and supported symbols."
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("Wrote market-data.json with", len(result["items"]), "successful symbols")
    if result["errors"]:
        print("Some symbols failed:", json.dumps(result["errors"]))


if __name__ == "__main__":
    main()
