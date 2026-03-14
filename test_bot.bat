@echo off
REM Quick test script for trading bot
REM Run this after setting up your .env file

echo ============================================================
echo BINANCE FUTURES TRADING BOT - QUICK TEST
echo ============================================================
echo.

REM Check if .env exists
if not exist ".env" (
    echo ERROR: .env file not found!
    echo.
    echo Please run setup first:
    echo   python setup.py
    echo.
    pause
    exit /b 1
)

echo Step 1: Checking balance...
echo ------------------------------------------------------------
python cli.py balance
echo.

echo Step 2: Placing MARKET order (0.001 BTCUSDT BUY)...
echo ------------------------------------------------------------
echo y | python cli.py order BTCUSDT BUY MARKET 0.001 -v
echo.

echo Step 3: Placing LIMIT order (0.001 BTCUSDT SELL @ high price)...
echo ------------------------------------------------------------
echo y | python cli.py order BTCUSDT SELL LIMIT 0.001 --price 150000 -v
echo.

echo Step 4: Checking open orders...
echo ------------------------------------------------------------
python cli.py open-orders --symbol BTCUSDT
echo.

echo Step 5: Checking position...
echo ------------------------------------------------------------
python cli.py position BTCUSDT
echo.

echo ============================================================
echo TEST COMPLETE!
echo ============================================================
echo.
echo Check the logs\ folder for detailed log files.
echo.
echo To cancel open orders, use:
echo   python cli.py cancel BTCUSDT ^<order_id^>
echo.
pause
