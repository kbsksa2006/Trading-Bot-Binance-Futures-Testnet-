#!/usr/bin/env python3
"""
Example script demonstrating MARKET and LIMIT orders.
This script places one of each type and logs the results.

Run this after setting up your .env file with API credentials.
"""

import sys
from pathlib import Path
from decimal import Decimal

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from bot.client import BinanceFuturesClient, BinanceAPIError
from bot.validators import validate_order_params
from bot.orders import format_order_request, format_order_response, print_success_message, print_failure_message
from bot.logging_config import logger


def load_credentials():
    """Load credentials from .env file."""
    env_file = Path(__file__).parent / ".env"
    
    if not env_file.exists():
        raise FileNotFoundError(
            ".env file not found. Please create it with your API credentials."
        )
    
    api_key = None
    api_secret = None
    
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line.startswith("BINANCE_API_KEY="):
                api_key = line.split("=", 1)[1].strip()
            elif line.startswith("BINANCE_API_SECRET="):
                api_secret = line.split("=", 1)[1].strip()
    
    if not api_key or not api_secret:
        raise ValueError("Invalid credentials in .env file")
    
    return api_key, api_secret


def main():
    """Run example trades."""
    
    print("=" * 70)
    print("BINANCE FUTURES TRADING BOT - EXAMPLE TRADES")
    print("=" * 70)
    print()
    
    # Load credentials
    try:
        print("Loading API credentials...")
        api_key, api_secret = load_credentials()
        print("✓ Credentials loaded successfully\n")
    except Exception as e:
        print(f"✗ Error loading credentials: {e}")
        print("\nMake sure you've created a .env file with your API key and secret.")
        print("Copy .env.example to .env and fill in your credentials.")
        return 1
    
    # Initialize client
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
    
    # Check balance first
    try:
        print("Checking account balance...")
        balances = client.get_account_balance()
        usdt_balance = next((b for b in balances if b.get("asset") == "USDT"), None)
        
        if usdt_balance:
            available = usdt_balance.get("availableBalance", "0")
            total = usdt_balance.get("balance", "0")
            print(f"USDT Balance: {total} (Available: {available})")
        else:
            print("No USDT balance found")
        print()
    except Exception as e:
        print(f"Error checking balance: {e}\n")
    
    # Example 1: MARKET Order
    print("=" * 70)
    print("EXAMPLE 1: PLACING A MARKET BUY ORDER")
    print("=" * 70)
    print()
    
    try:
        # Validate parameters
        symbol, side, order_type, quantity, price = validate_order_params(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity="0.001",
            price=None,
        )
        
        # Show order request
        print(format_order_request(symbol, side, order_type, quantity, price))
        print()
        
        # Place market order
        print("Placing MARKET order...")
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
        
        # Show response
        print()
        print(format_order_response(response))
        print_success_message(response)
        
        market_order_id = response.get("orderId")
        print(f"✓ MARKET ORDER COMPLETED (ID: {market_order_id})\n")
        
    except BinanceAPIError as e:
        print(f"✗ Market order failed: {e}\n")
        market_order_id = None
    except Exception as e:
        print(f"✗ Unexpected error: {e}\n")
        market_order_id = None
    
    # Example 2: LIMIT Order
    print("=" * 70)
    print("EXAMPLE 2: PLACING A LIMIT BUY ORDER")
    print("=" * 70)
    print()
    
    try:
        # Get current market price (we'll use a reasonable estimate)
        # In a real scenario, you'd fetch ticker data
        current_price_estimate = 95000  # Estimate for BTC
        limit_price = current_price_estimate * 0.95  # 5% below estimated price
        
        # Validate parameters
        symbol, side, order_type, quantity, price = validate_order_params(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity="0.001",
            price=str(limit_price),
        )
        
        # Show order request
        print(format_order_request(symbol, side, order_type, quantity, price))
        print(f"(Estimated market price: ~{current_price_estimate}, Limit price: {price})")
        print()
        
        # Place limit order
        print("Placing LIMIT order...")
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            time_in_force="GTC",
        )
        
        # Show response
        print()
        print(format_order_response(response))
        print_success_message(response)
        
        limit_order_id = response.get("orderId")
        print(f"✓ LIMIT ORDER PLACED (ID: {limit_order_id})\n")
        print("Note: This LIMIT order may not fill immediately if the price is below market.")
        print(f"You can check its status with: python cli.py position BTCUSDT")
        print(f"Or cancel it with: python cli.py cancel BTCUSDT {limit_order_id}\n")
        
    except BinanceAPIError as e:
        print(f"✗ Limit order failed: {e}\n")
    except Exception as e:
        print(f"✗ Unexpected error: {e}\n")
    
    # Summary
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    print("Check the 'logs/' directory for detailed log files.")
    print("Each trading session creates a new timestamped log file.")
    print()
    print("Next steps:")
    print("  • View balance:     python cli.py balance")
    print("  • View position:    python cli.py position BTCUSDT")
    print("  • View open orders: python cli.py open-orders")
    print("  • Cancel order:     python cli.py cancel BTCUSDT <order_id>")
    print()
    print("=" * 70)
    print("Happy trading! 📈")
    print("=" * 70)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
