"""
Crypto Price Alert Bot
Monitors cryptocurrency prices via the Coinbase API and sends
real-time Telegram alerts when user-defined thresholds are crossed.
"""

import requests
import time
import json
import os
import argparse
from datetime import datetime

# --- Config (set via environment variables or command-line args) ---
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
POLL_INTERVAL = int(os.environ.get("POLL_INTERVAL", "60"))  # seconds


def get_price(pair: str) -> float | None:
    """Fetch the current spot price for a trading pair from Coinbase."""
    url = f"https://api.coinbase.com/v2/prices/{pair}/spot"
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        return float(resp.json()["data"]["amount"])
    except Exception as e:
        print(f"[{timestamp()}] ⚠️  Price fetch error for {pair}: {e}")
        return None


def send_telegram(token: str, chat_id: str, message: str) -> bool:
    """Send a message via Telegram Bot API."""
    if not token or not chat_id:
        print(f"[{timestamp()}] 📵 Telegram not configured — message: {message}")
        return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}
    try:
        resp = requests.post(url, json=payload, timeout=5)
        return resp.status_code == 200
    except Exception as e:
        print(f"[{timestamp()}] ⚠️  Telegram error: {e}")
        return False


def timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_alert(pair: str, price: float, alert: dict, direction: str) -> str:
    threshold = alert["threshold"]
    pct_diff = abs(price - threshold) / threshold * 100
    emoji = "🔴" if direction == "below" else "🟢"
    return (
        f"{emoji} <b>Price Alert: {pair}</b>\n"
        f"Current price: <b>${price:,.2f}</b>\n"
        f"Threshold crossed: ${threshold:,.2f} ({direction})\n"
        f"Difference: {pct_diff:.2f}%\n"
        f"Time: {timestamp()}"
    )


def run(config: dict, token: str, chat_id: str, interval: int):
    """Main monitoring loop."""
    alerts = config.get("alerts", [])
    triggered = {}  # track which alerts have fired to avoid spam

    print(f"[{timestamp()}] 🤖 Price Alert Bot started")
    print(f"[{timestamp()}] Monitoring {len(alerts)} alert(s) — checking every {interval}s")
    print()

    for alert in alerts:
        key = f"{alert['pair']}_{alert['threshold']}_{alert['direction']}"
        triggered[key] = False

    while True:
        for alert in alerts:
            pair = alert["pair"]
            threshold = float(alert["threshold"])
            direction = alert["direction"]  # "above" or "below"
            key = f"{pair}_{threshold}_{direction}"

            price = get_price(pair)
            if price is None:
                continue

            crossed = (direction == "above" and price >= threshold) or \
                      (direction == "below" and price <= threshold)

            # Reset trigger if price moves back past threshold
            reset = (direction == "above" and price < threshold * 0.995) or \
                    (direction == "below" and price > threshold * 1.005)

            if reset and triggered[key]:
                triggered[key] = False
                print(f"[{timestamp()}] 🔄 Alert reset: {pair} threshold ${threshold:,.2f} ({direction})")

            if crossed and not triggered[key]:
                triggered[key] = True
                msg = format_alert(pair, price, alert, direction)
                print(f"[{timestamp()}] 🚨 ALERT: {pair} @ ${price:,.2f} — threshold ${threshold:,.2f} ({direction})")
                send_telegram(token, chat_id, msg)
            else:
                print(f"[{timestamp()}] {pair}: ${price:,.2f}  (target {direction} ${threshold:,.2f})")

        time.sleep(interval)


def main():
    parser = argparse.ArgumentParser(description="Crypto Price Alert Bot")
    parser.add_argument("--config", "-c", default="alerts.json", help="Path to alerts config JSON")
    parser.add_argument("--token", default=TELEGRAM_TOKEN, help="Telegram bot token")
    parser.add_argument("--chat-id", default=TELEGRAM_CHAT_ID, help="Telegram chat ID")
    parser.add_argument("--interval", type=int, default=POLL_INTERVAL, help="Poll interval in seconds")
    parser.add_argument("--demo", action="store_true", help="Run with demo config (no Telegram required)")
    args = parser.parse_args()

    if args.demo:
        config = {
            "alerts": [
                {"pair": "BTC-USD", "threshold": 90000, "direction": "above"},
                {"pair": "BTC-USD", "threshold": 80000, "direction": "below"},
                {"pair": "ETH-USD", "threshold": 3000,  "direction": "above"},
            ]
        }
    elif os.path.exists(args.config):
        with open(args.config) as f:
            config = json.load(f)
    else:
        print(f"❌ Config file not found: {args.config}")
        print("   Run with --demo to test, or create an alerts.json file.")
        print("\nExample alerts.json:")
        print(json.dumps({
            "alerts": [
                {"pair": "BTC-USD", "threshold": 90000, "direction": "above"},
                {"pair": "ETH-USD", "threshold": 2500,  "direction": "below"},
            ]
        }, indent=2))
        return

    run(config, args.token, args.chat_id, args.interval)


if __name__ == "__main__":
    main()
