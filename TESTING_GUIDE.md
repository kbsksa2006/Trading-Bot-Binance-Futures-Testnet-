# Testing Guide

This guide walks you through testing the trading bot on Binance Futures Testnet.

## Prerequisites

1. **Get Testnet Credentials**
   - Visit: https://testnet.binancefuture.com
   - Register or login
   - Click on "API Key" in the top menu
   - Create a new API key (enable Futures Trading permission)
   - Copy your API Key and Secret

2. **Install Dependencies**
   ```bash
   cd trading_bot
   pip install -r requirements.txt
   ```

3. **Set Up Credentials**
   
   Option A: Run the setup script
   ```bash
   python setup.py
   ```
   
   Option B: Create `.env` file manually
   ```env
   BINANCE_API_KEY=your_api_key_here
   BINANCE_API_SECRET=your_secret_here
   ```

## Test 1: Check Balance

Before placing orders, verify your connection works:

```bash
python cli.py balance
```

Expected output:
```
============================================================
ACCOUNT BALANCE
============================================================
USDT Balance: 10000.0 (Available: 10000.0)
============================================================
```

If you see an error, check your credentials.

## Test 2: Place a MARKET Order (Buy)

Place a small market buy order:

```bash
python cli.py order BTCUSDT BUY MARKET 0.001
```

The bot will:
1. Show you the order summary
2. Ask for confirmation (type "yes")
3. Place the order
4. Display the response

Expected output:
```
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
Order ID:      12345678
Symbol:        BTCUSDT
Side:          BUY
Type:          MARKET
Status:        FILLED
Original Qty:  0.001
Executed Qty:  0.001
Avg Price:     95234.50
...

✓ Order placed successfully! (ID: 12345678, Status: FILLED)
```

## Test 3: Place a LIMIT Order (Sell)

Now place a limit sell order at a higher price:

```bash
python cli.py order BTCUSDT SELL LIMIT 0.001 --price 100000
```

This creates a sell order that will execute if BTC reaches $100,000.

Expected output:
```
============================================================
ORDER REQUEST SUMMARY
============================================================
Symbol:        BTCUSDT
Side:          SELL
Type:          LIMIT
Quantity:      0.001
Price:         100000
============================================================

Confirm order? (yes/no): yes

============================================================
ORDER RESPONSE DETAILS
============================================================
Order ID:      12345679
Symbol:        BTCUSDT
Side:          SELL
Type:          LIMIT
Status:        NEW
Original Qty:  0.001
Executed Qty:  0.000
Price:         100000
Time in Force: GTC
============================================================

✓ Order placed successfully! (ID: 12345679, Status: NEW)
```

Note: Status is "NEW" because the order hasn't filled yet.

## Test 4: View Open Orders

See your active orders:

```bash
python cli.py open-orders --symbol BTCUSDT
```

Expected output:
```
============================================================
OPEN ORDERS FOR BTCUSDT
============================================================
Found 1 open order(s):

[1] Order ID: 12345679
    Symbol: BTCUSDT
    Side:   SELL
    Type:   LIMIT
    Qty:    0.001
    Price:  100000
    Status: NEW
============================================================
```

## Test 5: Cancel an Order

Cancel the limit order you just placed:

```bash
python cli.py cancel BTCUSDT 12345679
```

Expected output:
```
Cancelling order 12345679 for BTCUSDT...
============================================================
ORDER CANCELLED
============================================================
Order ID: 12345679
Status:   CANCELED
============================================================
```

## Test 6: Check Position

See your current position:

```bash
python cli.py position BTCUSDT
```

Expected output:
```
============================================================
POSITION FOR BTCUSDT
============================================================
Position Amount: 0.001
Entry Price:     95234.50
Unrealized PNL:  12.34
Leverage:        1x
============================================================
```

## Alternative: Run Example Script

Instead of running individual commands, you can run the example script:

```bash
python example_trades.py
```

This automatically:
- Places a MARKET order
- Places a LIMIT order
- Shows all results
- Logs everything to file

## Checking Logs

All trading activity is logged to the `logs/` directory:

```bash
# View latest log file
ls logs/

# On Windows
dir logs\
```

Log files are named like: `trading_bot_20260314_193045.log`

Each log entry shows:
- Timestamp
- Log level (INFO, ERROR, etc.)
- Module name
- Function and line number
- Message

Example:
```
2026-03-14 19:30:45 | INFO     | trading_bot | place_order:256 | Placing MARKET BUY order for 0.001 BTCUSDT
2026-03-14 19:30:46 | INFO     | trading_bot | _request:125 | Response: {'orderId': 12345678, ...}
```

## Common Issues

### "Credentials not found"
- Make sure `.env` file exists in the `trading_bot` directory
- Check that `BINANCE_API_KEY` and `BINANCE_API_SECRET` are set correctly
- No extra spaces or quotes around values

### "Insufficient balance"
- Visit https://testnet.binancefuture.com to add test funds
- Make sure you're using USDT-M futures, not COIN-M

### "Invalid symbol"
- Symbols must be uppercase: `BTCUSDT` not `btcusdt`
- No spaces or special characters

### "API Error -1001"
- Usually means invalid parameters (price too far from market, wrong quantity, etc.)
- Try a more realistic price or smaller quantity

### Network timeout
- Check your internet connection
- Testnet sometimes has issues - wait a minute and retry

## Success Criteria

You've successfully tested the bot when you can:
✅ Check your balance  
✅ Place a MARKET order that fills immediately  
✅ Place a LIMIT order that sits in the order book  
✅ View your open orders  
✅ Cancel an order  
✅ See your position  
✅ Find log files with detailed trade history  

## What's Next?

Once testing is complete, you should have:

1. **Source code** - All Python files in `trading_bot/`
2. **README.md** - Documentation with usage examples
3. **requirements.txt** - Dependency list
4. **Log files** - In `logs/` directory showing:
   - At least one MARKET order execution
   - At least one LIMIT order execution
   - Timestamped entries with request/response details

Submit these along with any notes about your testing experience.

---

**Pro tip**: The testnet can be slow sometimes. If an order seems stuck, check its status with:
```bash
python cli.py open-orders --symbol BTCUSDT
```

Don't spam the API with repeated requests - give it time to process.
