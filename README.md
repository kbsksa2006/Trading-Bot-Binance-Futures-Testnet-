# Binance Futures Trading Bot 🚀

A clean, production-ready Python trading bot for **Binance Futures Testnet** (USDT-M). Built with proper error handling, logging, and a user-friendly CLI.

---

## What This Does

This bot lets you place **Market** and **Limit** orders on Binance Futures Testnet through a simple command-line interface. It's built like a real trading system - structured code, solid error handling, and detailed logging.

---

## Quick Start

### 1. Get Your Testnet Credentials

First, head over to [Binance Futures Testnet](https://testnet.binancefuture.com) and:
- Register an account (or login)
- Generate your API Key and Secret
- Keep these handy - you'll need them

### 2. Install Dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

That's it - just `requests` library. No heavy frameworks.

### 3. Set Up Your Credentials

Create a `.env` file in the `trading_bot` directory:

```env
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_secret_here
```

Or set them as environment variables:

```bash
# Windows PowerShell
$env:BINANCE_API_KEY="your_key"
$env:BINANCE_API_SECRET="your_secret"

# Linux/Mac
export BINANCE_API_KEY="your_key"
export BINANCE_API_SECRET="your_secret"
```

---

## Usage

### Place a Market Order

```bash
# Buy 0.001 BTC at market price
python cli.py order BTCUSDT BUY MARKET 0.001

# Sell 0.01 ETH at market price
python cli.py order ETHUSDT SELL MARKET 0.01
```

### Place a Limit Order

```bash
# Buy 0.001 BTC at $50,000
python cli.py order BTCUSDT BUY LIMIT 0.001 --price 50000

# Sell 0.01 ETH at $2,000
python cli.py order ETHUSDT SELL LIMIT 0.01 --price 2000
```

### Check Your Balance

```bash
# Quick balance (just USDT)
python cli.py balance

# Detailed balance (all assets)
python cli.py balance --verbose
```

### Check Position

```bash
python cli.py position BTCUSDT
```

### View Open Orders

```bash
# All open orders
python cli.py open-orders

# Filter by symbol
python cli.py open-orders --symbol BTCUSDT
```

### Cancel an Order

```bash
python cli.py cancel BTCUSDT 123456789
```

---

## Command Reference

### `order` - Place New Order

```
usage: cli.py order [-h] [-v] [--price PRICE] [--time-in-force {GTC,IOC,FOK}]
                    symbol side type quantity

positional arguments:
  symbol                Trading pair (e.g., BTCUSDT, ETHUSDT)
  side                  BUY or SELL
  type                  MARKET or LIMIT
  quantity              Order quantity

optional arguments:
  -h, --help            Show help message
  -v, --verbose         Skip confirmation prompt
  --price PRICE         Limit price (required for LIMIT orders)
  --time-in-force       Time in force: GTC, IOC, or FOK (default: GTC)
```

### `balance` - Check Account Balance

```
usage: cli.py balance [-h] [-v]

optional arguments:
  -v, --verbose    Show all assets with non-zero balance
```

### `position` - Check Position

```
usage: cli.py position [-h] symbol

positional arguments:
  symbol    Trading pair symbol
```

### `cancel` - Cancel Order

```
usage: cli.py cancel [-h] symbol order_id

positional arguments:
  symbol    Trading pair symbol
  order_id  Order ID to cancel
```

### `open-orders` - List Open Orders

```
usage: cli.py open-orders [-h] [--symbol SYMBOL]

optional arguments:
  --symbol SYMBOL    Filter by symbol (optional)
```

---

## Examples

### Example 1: Market Buy Order

```bash
$ python cli.py order BTCUSDT BUY MARKET 0.001

============================================================
ORDER REQUEST SUMMARY
============================================================
Symbol:        BTCUSDT
Side:          BUY
Type:          MARKET
Quantity:      0.001
============================================================

Confirm order? (yes/no): yes

============================================================
ORDER RESPONSE DETAILS
============================================================
Order ID:      8374629
Symbol:        BTCUSDT
Side:          BUY
Type:          MARKET
Status:        FILLED
Original Qty:  0.001
Executed Qty:  0.001
Avg Price:     95234.50
Price:         0
Time in Force: GTC
============================================================

✓ Order placed successfully! (ID: 8374629, Status: FILLED)
✓ Executed: 0.001 @ Avg Price: 95234.50
```

### Example 2: Limit Sell Order

```bash
$ python cli.py order ETHUSDT SELL LIMIT 0.01 --price 2000

============================================================
ORDER REQUEST SUMMARY
============================================================
Symbol:        ETHUSDT
Side:          SELL
Type:          LIMIT
Quantity:      0.01
Price:         2000
============================================================

Confirm order? (yes/no): yes

============================================================
ORDER RESPONSE DETAILS
============================================================
Order ID:      8374630
Symbol:        ETHUSDT
Side:          SELL
Type:          LIMIT
Status:        NEW
Original Qty:  0.01
Executed Qty:  0.000
Avg Price:     N/A
Price:         2000
Time in Force: GTC
============================================================

✓ Order placed successfully! (ID: 8374630, Status: NEW)
```

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package info
│   ├── client.py            # Binance API client wrapper
│   ├── validators.py        # Input validation logic
│   ├── orders.py            # Order formatting & helpers
│   └── logging_config.py    # Logging setup
├── cli.py                   # Main CLI entry point
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── .env                    # API credentials (create this)
```

### What Each Module Does

- **`client.py`**: Handles all API communication - authentication, request signing, error handling
- **`validators.py`**: Validates user input before sending to API
- **`orders.py`**: Formats order requests/responses for display
- **`logging_config.py`**: Sets up logging to file and console
- **`cli.py`**: Command-line interface using argparse

---

## Features

✅ **Core Trading Functions**
- Market orders (instant execution at current price)
- Limit orders (execute at specified price or better)
- Both BUY and SELL sides
- Support for GTC, IOC, FOK time-in-force

✅ **Error Handling**
- Input validation (symbol format, quantity, price)
- API error handling with clear messages
- Network timeout protection
- Graceful exception handling

✅ **Logging**
- All API requests logged to file
- Timestamped log entries
- Rotating log files (5MB max, keeps 3 backups)
- Console output for important events

✅ **Clean Code Structure**
- Separated concerns (API layer, validation, CLI)
- Type hints throughout
- Comprehensive docstrings
- Easy to extend and maintain

---

## Assumptions

- You're using **Binance Futures Testnet** (not mainnet)
- Your API key has **Futures Trading permissions** enabled
- You have sufficient balance in your testnet account
- Python 3.8+ is installed

---

## Troubleshooting

### "Credentials not found"
Make sure you've created the `.env` file with your API key and secret, or set them as environment variables.

### "Invalid symbol format"
Symbols must be in uppercase format like `BTCUSDT`, `ETHUSDT`, etc.

### "Quantity seems too large"
The bot has built-in sanity checks. Double-check your quantity - are you sure you want to trade 1000 BTC?

### "API Error -1001: Order would trigger immediate stop"
This usually means your limit price is too far from market price. Try a more realistic price.

### "Insufficient balance"
Check your testnet balance with `python cli.py balance`. You might need to add funds on the testnet website.

---

## Log Files

All trading activity is logged to the `logs/` directory. Each session creates a new timestamped log file.

Example log entry:
```
2026-03-14 19:30:45 | INFO     | trading_bot | place_order:256 | Placing MARKET BUY order for 0.001 BTCUSDT
2026-03-14 19:30:46 | INFO     | trading_bot | place_order:289 | Order placed successfully - ID: 8374629, Status: FILLED
```

---

## Safety Notes

⚠️ **This is for TESTNET only** - Don't use real money with this code without thorough testing and understanding of risks.

⚠️ **Keep your API secret secure** - Never commit your `.env` file to version control (it's in `.gitignore`).

⚠️ **Test thoroughly** - Always test with small amounts first, even on testnet.

---

## Extending the Bot

Want to add more features? Here are some ideas:

- **Stop-Limit Orders**: Add validation for stopPrice parameter
- **Batch Orders**: Place multiple orders at once
- **Position Management**: Auto-close positions at profit/loss targets
- **Web UI**: Build a simple Flask/FastAPI interface
- **Strategy Bot**: Implement basic trading strategies (RSI, MA crossovers)

The code is structured to make extensions easy. Just follow the existing patterns.

---

## That's It!

You've got a working trading bot. Play around with it on testnet, learn how futures trading works, and most importantly - **have fun building!**

Got questions or find a bug? Feel free to reach out.

Happy trading! 📈
