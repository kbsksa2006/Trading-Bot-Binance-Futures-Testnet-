"""Order placement logic and formatting."""

from typing import Dict, Any, Optional
from decimal import Decimal

from .logging_config import logger


def format_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: Decimal,
    price: Optional[Decimal] = None,
) -> str:
    """
    Format order request summary for display.
    
    Args:
        symbol: Trading pair symbol
        side: Order side (BUY/SELL)
        order_type: Order type (MARKET/LIMIT)
        quantity: Order quantity
        price: Limit price (optional)
    
    Returns:
        Formatted string with order details
    """
    lines = [
        "=" * 60,
        "ORDER REQUEST SUMMARY",
        "=" * 60,
        f"Symbol:        {symbol}",
        f"Side:          {side}",
        f"Type:          {order_type}",
        f"Quantity:      {quantity}",
    ]
    
    if price:
        lines.append(f"Price:         {price}")
    
    lines.append("=" * 60)
    
    return "\n".join(lines)


def format_order_response(response: Dict[str, Any]) -> str:
    """
    Format order response for display.
    
    Args:
        response: Order response from Binance API
    
    Returns:
        Formatted string with order response details
    """
    lines = [
        "=" * 60,
        "ORDER RESPONSE DETAILS",
        "=" * 60,
        f"Order ID:      {response.get('orderId', 'N/A')}",
        f"Symbol:        {response.get('symbol', 'N/A')}",
        f"Side:          {response.get('side', 'N/A')}",
        f"Type:          {response.get('type', 'N/A')}",
        f"Status:        {response.get('status', 'N/A')}",
        f"Original Qty:  {response.get('origQty', 'N/A')}",
        f"Executed Qty:  {response.get('executedQty', 'N/A')}",
        f"Avg Price:     {response.get('avgPrice', 'N/A') or 'N/A'}",
        f"Price:         {response.get('price', 'N/A')}",
        f"Time in Force: {response.get('timeInForce', 'N/A')}",
        f"Create Time:   {response.get('updateTime', 'N/A')}",
        "=" * 60,
    ]
    
    return "\n".join(lines)


def print_success_message(response: Dict[str, Any]) -> None:
    """
    Print success message after order placement.
    
    Args:
        response: Order response from Binance API
    """
    order_id = response.get("orderId")
    status = response.get("status")
    executed_qty = response.get("executedQty", "0")
    avg_price = response.get("avgPrice")
    
    message = f"✓ Order placed successfully! (ID: {order_id}, Status: {status})"
    
    if executed_qty and Decimal(executed_qty) > 0:
        message += f"\n✓ Executed: {executed_qty}"
        if avg_price:
            message += f" @ Avg Price: {avg_price}"
    
    logger.info(message)
    print(f"\n{message}\n")


def print_failure_message(error: Exception) -> None:
    """
    Print failure message when order placement fails.
    
    Args:
        error: Exception that occurred
    """
    message = f"✗ Order failed: {str(error)}"
    logger.error(message)
    print(f"\n{message}\n")


def get_order_status_message(status: str) -> str:
    """
    Get human-readable status message.
    
    Args:
        status: Order status code from Binance
    
    Returns:
        Human-readable status description
    """
    status_messages = {
        "NEW": "Order is new and active",
        "PARTIALLY_FILLED": "Order partially filled",
        "FILLED": "Order completely filled",
        "CANCELED": "Order was cancelled",
        "REJECTED": "Order was rejected",
        "EXPIRED": "Order expired",
    }
    
    return status_messages.get(status, f"Unknown status: {status}")
