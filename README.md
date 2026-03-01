# Crypto Price Alert Bot

A lightweight Python bot that monitors cryptocurrency prices in real time and sends instant **Telegram notifications** when your target price thresholds are crossed — up or down.

No exchange account needed. Uses the free [Coinbase public API](https://api.coinbase.com/v2/prices).

## What it does

- Polls live BTC, ETH (or any Coinbase pair) prices every N seconds
- Fires a Telegram alert when price crosses above or below a set threshold
- Auto-resets alerts once price moves back past the threshold — no duplicate spam
- Configurable via a simple JSON file — no code changes needed to add new alerts
- Runs as a background process; can be set up as a system service

## Example alert (Telegram message)

```
🔴 Price Alert: BTC-USD
Current price: $79,842.00
Threshold crossed: $80,000 (below)
Difference: 0.20%
Time: 2026-03-01 14:33:07
```

## Usage

```bash
# Install dependencies
pip install -r requirements.txt

# Demo mode (no Telegram needed — prints to terminal)
python main.py --demo

# Live mode with Telegram notifications
TELEGRAM_TOKEN=your_bot_token \
TELEGRAM_CHAT_ID=your_chat_id \
python main.py --config alerts.json --interval 30
```

## alerts.json format

```json
{
  "alerts": [
    {"pair": "BTC-USD", "threshold": 90000, "direction": "above"},
    {"pair": "BTC-USD", "threshold": 80000, "direction": "below"},
    {"pair": "ETH-USD", "threshold": 3000,  "direction": "above"}
  ]
}
```

## Environment variables

| Variable | Description |
|---|---|
| `TELEGRAM_TOKEN` | Your Telegram bot token (from @BotFather) |
| `TELEGRAM_CHAT_ID` | Your Telegram chat ID |
| `POLL_INTERVAL` | Seconds between price checks (default: 60) |

## Tech stack

- Python 3.8+
- `requests` — Coinbase API + Telegram Bot API
- Zero heavy dependencies — runs anywhere Python runs
