#!/usr/bin/env python3
"""
Binance Futures Trading Bot - CLI Interface

A command-line interface for placing orders on Binance Futures Testnet.
"""

import argparse
import sys
from pathlib import Path
from decimal import Decimal
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from bot.client import BinanceFuturesClient, BinanceAPIError
from bot.validators import validate_order_params, ValidationError
from bot.orders import (
    format_order_request,
    format_order_response,
    print_success_message,
    print_failure_message,
)
from bot.logging_config import logger


def load_credentials() -> tuple:
    """
    Load API credentials from environment or config file.
    
    Returns:
        Tuple of (api_key, api_secret)
    
    Raises:
        FileNotFoundError: If credentials file not found
        ValueError: If credentials are invalid
    """
    # Try to load from .env file first
    env_file = Path(__file__).parent.parent / ".env"
    
    if env_file.exists():
        try:
            with open(env_file) as f:
                api_key = None
                api_secret = None
                
                for line in f:
                    line = line.strip()
                    if line.startswith("BINANCE_API_KEY="):
                        api_key = line.split("=", 1)[1].strip()
                    elif line.startswith("BINANCE_API_SECRET="):
                        api_secret = line.split("=", 1)[1].strip()
                
                if api_key and api_secret:
                    logger.info("Loaded credentials from .env file")
                    return api_key, api_secret
        except Exception as e:
            logger.warning(f"Failed to load .env file: {e}")
    
    # Fallback to environment variables
    import os
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if api_key and api_secret:
        logger.info("Loaded credentials from environment variables")
        return api_key, api_secret
    
    raise FileNotFoundError(
        "Credentials not found. Please set BINANCE_API_KEY and BINANCE_API_SECRET "
        "environment variables or create a .env file."
    )


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser with all subcommands."""
    
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Trading Bot - Place orders on testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a market buy order
  python cli.py order BTCUSDT BUY MARKET 0.001
  
  # Place a limit sell order
  python cli.py order ETHUSDT SELL LIMIT 0.01 --price 2000
  
  # Check account balance
  python cli.py balance
  
  # Check position
  python cli.py position BTCUSDT

For more information, see README.md
        """,
    )
    
    # Create subparsers
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Order command
    order_parser = subparsers.add_parser(
        "order",
        help="Place a new order",
        description="Place a market or limit order on Binance Futures Testnet",
    )
    
    order_parser.add_argument(
        "symbol",
        type=str,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)",
    )
    
    order_parser.add_argument(
        "side",
        type=str,
        choices=["BUY", "SELL"],
        help="Order side (BUY or SELL)",
    )
    
    order_parser.add_argument(
        "type",
        type=str,
        choices=["MARKET", "LIMIT"],
        help="Order type (MARKET or LIMIT)",
    )
    
    order_parser.add_argument(
        "quantity",
        type=str,
        help="Order quantity (e.g., 0.001)",
    )
    
    order_parser.add_argument(
        "--price",
        type=str,
        default=None,
        help="Limit price (required for LIMIT orders, ignored for MARKET)",
    )
    
    order_parser.add_argument(
        "--time-in-force",
        type=str,
        choices=["GTC", "IOC", "FOK"],
        default="GTC",
        help="Time in force (default: GTC, only applies to LIMIT orders)",
    )
    
    order_parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output",
    )
    
    # Balance command
    balance_parser = subparsers.add_parser(
        "balance",
        help="Check account balance",
        description="Display account balance information",
    )
    
    balance_parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed balance for all assets",
    )
    
    # Position command
    position_parser = subparsers.add_parser(
        "position",
        help="Check position for a symbol",
        description="Display current position for a trading pair",
    )
    
    position_parser.add_argument(
        "symbol",
        type=str,
        help="Trading pair symbol (e.g., BTCUSDT)",
    )
    
    # Cancel order command
    cancel_parser = subparsers.add_parser(
        "cancel",
        help="Cancel an existing order",
        description="Cancel an open order by ID",
    )
    
    cancel_parser.add_argument(
        "symbol",
        type=str,
        help="Trading pair symbol",
    )
    
    cancel_parser.add_argument(
        "order_id",
        type=int,
        help="Order ID to cancel",
    )
    
    # Open orders command
    open_orders_parser = subparsers.add_parser(
        "open-orders",
        help="List open orders",
        description="Display all open orders or filter by symbol",
    )
    
    open_orders_parser.add_argument(
        "--symbol",
        type=str,
        default=None,
        help="Filter by symbol (optional)",
    )
    
    return parser


def handle_order(args, client: BinanceFuturesClient) -> int:
    """
    Handle order placement command.
    
    Args:
        args: Parsed command arguments
        client: BinanceFuturesClient instance
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Validate parameters
        symbol, side, order_type, quantity, price = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
        )
        
        # Print order request summary
        print(format_order_request(symbol, side, order_type, quantity, price))
        
        # Confirm before placing order
        if not args.verbose:
            confirm = input("\nConfirm order? (yes/no): ").strip().lower()
            if confirm not in ["yes", "y"]:
                print("Order cancelled.")
                return 0
        
        # Place the order
        response = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            time_in_force=getattr(args, "time_in_force", "GTC"),
        )
        
        # Print response
        print(format_order_response(response))
        print_success_message(response)
        
        return 0
        
    except ValidationError as e:
        print_failure_message(e)
        return 1
    except BinanceAPIError as e:
        print_failure_message(e)
        return 1
    except KeyboardInterrupt:
        print("\n\nOrder cancelled by user.")
        return 0
    except Exception as e:
        logger.exception("Unexpected error occurred")
        print_failure_message(e)
        return 1


def handle_balance(args, client: BinanceFuturesClient) -> int:
    """
    Handle balance query command.
    
    Args:
        args: Parsed command arguments
        client: BinanceFuturesClient instance
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        balances = client.get_account_balance()
        
        print("=" * 60)
        print("ACCOUNT BALANCE")
        print("=" * 60)
        
        # Filter to show only USDT by default, unless verbose
        if not args.verbose:
            usdt_balance = next(
                (b for b in balances if b.get("asset") == "USDT"), 
                None
            )
            if usdt_balance:
                available = usdt_balance.get("availableBalance", "0")
                total = usdt_balance.get("balance", "0")
                print(f"USDT Balance: {total}")
                print(f"Available:    {available}")
            else:
                print("No USDT balance found")
        else:
            # Show all balances
            for balance in balances:
                asset = balance.get("asset", "N/A")
                bal = balance.get("balance", "0")
                available = balance.get("availableBalance", "0")
                
                if Decimal(bal) > 0:
                    print(f"{asset}: {bal} (Available: {available})")
        
        print("=" * 60)
        
        return 0
        
    except BinanceAPIError as e:
        print_failure_message(e)
        return 1
    except Exception as e:
        logger.exception("Unexpected error occurred")
        print_failure_message(e)
        return 1


def handle_position(args, client: BinanceFuturesClient) -> int:
    """
    Handle position query command.
    
    Args:
        args: Parsed command arguments
        client: BinanceFuturesClient instance
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        position = client.get_position(symbol=args.symbol.upper())
        
        print("=" * 60)
        print(f"POSITION FOR {args.symbol.upper()}")
        print("=" * 60)
        
        if position:
            position_amt = position.get("positionAmt", "0")
            entry_price = position.get("entryPrice", "0")
            unrealized_pnl = position.get("unRealizedProfit", "0")
            leverage = position.get("leverage", "1")
            
            print(f"Position Amount: {position_amt}")
            print(f"Entry Price:     {entry_price}")
            print(f"Unrealized PNL:  {unrealized_pnl}")
            print(f"Leverage:        {leverage}x")
        else:
            print("No active position")
        
        print("=" * 60)
        
        return 0
        
    except BinanceAPIError as e:
        print_failure_message(e)
        return 1
    except Exception as e:
        logger.exception("Unexpected error occurred")
        print_failure_message(e)
        return 1


def handle_cancel(args, client: BinanceFuturesClient) -> int:
    """
    Handle order cancellation command.
    
    Args:
        args: Parsed command arguments
        client: BinanceFuturesClient instance
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        print(f"Cancelling order {args.order_id} for {args.symbol.upper()}...")
        
        response = client.cancel_order(
            symbol=args.symbol.upper(),
            order_id=args.order_id,
        )
        
        print("=" * 60)
        print("ORDER CANCELLED")
        print("=" * 60)
        print(f"Order ID: {response.get('orderId')}")
        print(f"Status:   {response.get('status')}")
        print("=" * 60)
        
        return 0
        
    except BinanceAPIError as e:
        print_failure_message(e)
        return 1
    except Exception as e:
        logger.exception("Unexpected error occurred")
        print_failure_message(e)
        return 1


def handle_open_orders(args, client: BinanceFuturesClient) -> int:
    """
    Handle open orders query command.
    
    Args:
        args: Parsed command arguments
        client: BinanceFuturesClient instance
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        orders = client.get_open_orders(
            symbol=args.symbol.upper() if args.symbol else None
        )
        
        print("=" * 60)
        print(f"OPEN ORDERS" + (f" FOR {args.symbol.upper()}" if args.symbol else ""))
        print("=" * 60)
        
        if not orders:
            print("No open orders found")
        else:
            print(f"Found {len(orders)} open order(s):\n")
            
            for i, order in enumerate(orders, 1):
                print(f"[{i}] Order ID: {order.get('orderId')}")
                print(f"    Symbol: {order.get('symbol')}")
                print(f"    Side:   {order.get('side')}")
                print(f"    Type:   {order.get('type')}")
                print(f"    Qty:    {order.get('origQty')}")
                print(f"    Price:  {order.get('price')}")
                print(f"    Status: {order.get('status')}")
                print()
        
        print("=" * 60)
        
        return 0
        
    except BinanceAPIError as e:
        print_failure_message(e)
        return 1
    except Exception as e:
        logger.exception("Unexpected error occurred")
        print_failure_message(e)
        return 1


def main() -> int:
    """
    Main entry point for CLI.
    
    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    parser = create_parser()
    args = parser.parse_args()
    
    # Check if command was provided
    if not args.command:
        parser.print_help()
        return 1
    
    # Load credentials
    try:
        api_key, api_secret = load_credentials()
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    
    # Initialize client
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
    
    # Route to appropriate handler
    handlers = {
        "order": handle_order,
        "balance": handle_balance,
        "position": handle_position,
        "cancel": handle_cancel,
        "open-orders": handle_open_orders,
    }
    
    handler = handlers.get(args.command)
    if handler:
        return handler(args, client)
    else:
        print(f"Unknown command: {args.command}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
