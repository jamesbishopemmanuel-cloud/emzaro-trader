#!/usr/bin/env python3
"""Fetch daily FX candles for the EMZARO Trader educational paper-trading dashboard."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_KEY = os.environ.get("TWELVE_DATA_API_KEY", "").strip()
SYMBOLS = ["EUR/USD", "GBP/USD", "USD/JPY", "USD/CHF", "AUD/USD", "USD/CAD", "NZD/USD", "EUR/GBP"]
OUT = Path("market-data.json")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = "gemini-3.5-flash-lite"


def fetch(symbol):
    query = urllib.parse.urlencode({
        "symbol": symbol,
        "interval": "1day",
        "outputsize": "35",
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


def analyze_with_gemini(items):
    """Return a constrained educational signal for the paper-trading simulator."""
    if not GEMINI_KEY:
        return {"status": "unconfigured", "action": "HOLD", "symbol": "EUR/USD",
                "confidence": 0, "reason": "Add GEMINI_API_KEY to GitHub Actions secrets."}
    compact = []
    for item in items:
        if item.get("latest"):
            compact.append({"symbol": item["symbol"], "latest_daily_candle": item["latest"],
                            "recent_closes": [v["close"] for v in item["values"][:8]]})
    prompt = (
        "You are an educational market-analysis assistant for a PAPER-TRADING simulator. "
         "Analyze only supplied daily OHLC data. Do not claim certainty or predict profits. "
        "Choose exactly one action BUY, SELL, or HOLD and one symbol from the supplied list. "
        "Prefer HOLD when evidence is weak or data is insufficient. "
        "Return ONLY valid JSON with keys action, symbol, confidence, reason. "
        "confidence must be an integer 0-100; reason must be under 240 characters. "
        "This output may only be used for virtual paper trades, never real orders.\nDATA: "
        + json.dumps(compact)
    )
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}}).encode()
    url = "https://generativelanguage.googleapis.com/v1beta/models/" + GEMINI_MODEL + ":generateContent?key=" + urllib.parse.quote(GEMINI_KEY)
    request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "User-Agent": "EMZARO-Trader/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=35) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            error_payload = json.loads(exc.read().decode("utf-8"))
            detail = error_payload.get("error", {}).get("message", "No provider detail returned.")
        except (json.JSONDecodeError, UnicodeDecodeError):
            detail = "The provider returned a non-JSON error response."
        raise RuntimeError(f"Gemini API HTTP {exc.code}: {detail}") from None
    raw = payload["candidates"][0]["content"]["parts"][0]["text"]
    signal = json.loads(raw)
    action = str(signal.get("action", "HOLD")).upper()
    symbols = {item["symbol"] for item in items}
    symbol = str(signal.get("symbol", "EUR/USD")).upper()
    if action not in {"BUY", "SELL", "HOLD"} or symbol not in symbols:
        raise ValueError("Gemini returned an invalid action or symbol.")
    try:
        confidence = max(0, min(100, int(signal.get("confidence", 0))))
    except (TypeError, ValueError):
        confidence = 0
    reason = str(signal.get("reason", "No explanation supplied."))[:240]
    return {"status": "ok", "action": action, "symbol": symbol,
            "confidence": confidence, "reason": reason}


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
        else:
            try:
                result["ai_analysis"] = analyze_with_gemini(result["items"])
            except Exception as exc:
                result["ai_analysis"] = {"status": "error", "action": "HOLD", "symbol": "EUR/USD",
                                         "confidence": 0, "reason": "Gemini analysis unavailable: " + str(exc)[:180]}
    OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("Wrote market-data.json with", len(result["items"]), "successful symbols")
    if result["errors"]:
        print("Some symbols failed:", json.dumps(result["errors"]))


if __name__ == "__main__":
    main()
