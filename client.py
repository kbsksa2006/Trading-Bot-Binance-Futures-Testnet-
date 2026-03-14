"""Binance Futures client wrapper for API interactions."""

import hmac
import hashlib
import time
from typing import Optional, Dict, Any
from urllib.parse import urlencode
from decimal import Decimal

import requests
from requests.exceptions import RequestException, Timeout, ConnectionError

from .logging_config import logger


class BinanceAPIError(Exception):
    """Custom exception for Binance API errors."""
    def __init__(self, code: int, msg: str):
        self.code = code
        self.msg = msg
        super().__init__(f"Binance API Error {code}: {msg}")


class BinanceFuturesClient:
    """
    Client for interacting with Binance Futures Testnet API.
    
    This class handles authentication, request signing, and provides
    methods for order placement and account information retrieval.
    """
    
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: str, api_secret: str, timeout: int = 10):
        """
        Initialize Binance Futures client.
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
            timeout: Request timeout in seconds (default: 10)
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout
        self.session = requests.Session()
        
        # Set default headers
        self.session.headers.update({
            "X-MBX-APIKEY": api_key,
            "Content-Type": "application/json",
        })
        
        logger.info("Binance Futures client initialized")
    
    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """
        Generate HMAC SHA256 signature for request parameters.
        
        Args:
            params: Dictionary of request parameters
        
        Returns:
            Hex-encoded signature string
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        
        return signature
    
    def _prepare_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare parameters by adding timestamp and signature.
        
        Args:
            params: Original request parameters
        
        Returns:
            Parameters with timestamp and signature added
        """
        params["timestamp"] = int(time.time() * 1000)
        params["recvWindow"] = 5000  # 5 seconds
        signature = self._generate_signature(params)
        params["signature"] = signature
        
        return params
    
    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API.
        
        Args:
            method: HTTP method (GET, POST, DELETE, PUT)
            endpoint: API endpoint path
            params: URL query parameters
            data: Request body data
        
        Returns:
            JSON response as dictionary
        
        Raises:
            BinanceAPIError: If API returns error
            RequestException: If network error occurs
        """
        url = f"{self.BASE_URL}{endpoint}"
        
        logger.debug(f"Making {method} request to {url}")
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=data,
                timeout=self.timeout,
            )
            
            response.raise_for_status()
            result = response.json()
            
            # Check for Binance error codes
            if isinstance(result, dict) and "code" in result and result["code"] < 0:
                raise BinanceAPIError(
                    code=result["code"],
                    msg=result.get("msg", "Unknown error"),
                )
            
            logger.debug(f"Response: {result}")
            return result
            
        except Timeout:
            logger.error(f"Request timeout for {endpoint}")
            raise BinanceAPIError(code=-1000, msg="Request timeout")
        except ConnectionError as e:
            logger.error(f"Connection error: {e}")
            raise BinanceAPIError(code=-1001, msg="Network connection error")
        except RequestException as e:
            logger.error(f"HTTP error: {e}")
            if hasattr(e.response, "json"):
                error_data = e.response.json()
                raise BinanceAPIError(
                    code=error_data.get("code", -1),
                    msg=error_data.get("msg", str(e)),
                )
            raise BinanceAPIError(code=-1002, msg=str(e))
    
    def get_account_balance(self) -> Dict[str, Any]:
        """
        Get account balance information.
        
        Returns:
            Account balance data
        
        Raises:
            BinanceAPIError: If API call fails
        """
        logger.info("Fetching account balance")
        
        params = {}
        signed_params = self._prepare_params(params)
        
        response = self._request(
            method="GET",
            endpoint="/fapi/v2/balance",
            params=signed_params,
        )
        
        logger.info(f"Account balance retrieved: {len(response)} assets")
        return response
    
    def get_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get position for a specific symbol.
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
        
        Returns:
            Position data or None if no position exists
        
        Raises:
            BinanceAPIError: If API call fails
        """
        logger.info(f"Fetching position for {symbol}")
        
        params = {"symbol": symbol}
        signed_params = self._prepare_params(params)
        
        response = self._request(
            method="GET",
            endpoint="/fapi/v2/positionRisk",
            params=signed_params,
        )
        
        # Filter for the requested symbol
        for pos in response:
            if pos.get("symbol") == symbol:
                position_amt = Decimal(pos.get("positionAmt", "0"))
                if position_amt != 0:
                    logger.info(f"Active position found for {symbol}")
                    return pos
        
        logger.info(f"No active position for {symbol}")
        return None
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: Decimal,
        price: Optional[Decimal] = None,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        """
        Place a new order.
        
        Args:
            symbol: Trading pair symbol
            side: Order side (BUY/SELL)
            order_type: Order type (MARKET/LIMIT)
            quantity: Order quantity
            price: Limit price (required for LIMIT orders)
            time_in_force: Time in force (GTC, IOC, FOK)
        
        Returns:
            Order response data
        
        Raises:
            BinanceAPIError: If order placement fails
        """
        logger.info(
            f"Placing {order_type} {side} order for {quantity} {symbol}"
            + (f" @ {price}" if price else "")
        )
        
        # Build order parameters
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": str(quantity),
        }
        
        # Add price and timeInForce for LIMIT orders
        if order_type == "LIMIT":
            if price is None:
                raise ValueError("Price is required for LIMIT orders")
            params["price"] = str(price)
            params["timeInForce"] = time_in_force
        
        # Add parameters for MARKET orders
        elif order_type == "MARKET":
            params["timeInForce"] = "GTC"  # Required for testnet
        
        # Sign parameters
        signed_params = self._prepare_params(params)
        
        # Place order
        response = self._request(
            method="POST",
            endpoint="/fapi/v1/order",
            params=signed_params,
        )
        
        logger.info(
            f"Order placed successfully - ID: {response.get('orderId')}, "
            f"Status: {response.get('status')}"
        )
        
        return response
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an existing order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID to cancel
        
        Returns:
            Cancellation response data
        
        Raises:
            BinanceAPIError: If cancellation fails
        """
        logger.info(f"Cancelling order {order_id} for {symbol}")
        
        params = {
            "symbol": symbol,
            "orderId": order_id,
        }
        
        signed_params = self._prepare_params(params)
        
        response = self._request(
            method="DELETE",
            endpoint="/fapi/v1/order",
            params=signed_params,
        )
        
        logger.info(f"Order {order_id} cancelled successfully")
        return response
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get status of an existing order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID to query
        
        Returns:
            Order status data
        
        Raises:
            BinanceAPIError: If query fails
        """
        logger.info(f"Querying order {order_id} status for {symbol}")
        
        params = {
            "symbol": symbol,
            "orderId": order_id,
        }
        
        signed_params = self._prepare_params(params)
        
        response = self._request(
            method="GET",
            endpoint="/fapi/v1/order",
            params=signed_params,
        )
        
        logger.info(
            f"Order status - ID: {response.get('orderId')}, "
            f"Status: {response.get('status')}, "
            f"Executed: {response.get('executedQty')}"
        )
        
        return response
    
    def get_open_orders(
        self, symbol: Optional[str] = None
    ) -> list:
        """
        Get open orders.
        
        Args:
            symbol: Trading pair symbol (optional, returns all if not specified)
        
        Returns:
            List of open orders
        
        Raises:
            BinanceAPIError: If query fails
        """
        logger.info(f"Fetching open orders" + (f" for {symbol}" if symbol else ""))
        
        params = {}
        if symbol:
            params["symbol"] = symbol
        
        signed_params = self._prepare_params(params)
        
        response = self._request(
            method="GET",
            endpoint="/fapi/v1/openOrders",
            params=signed_params,
        )
        
        logger.info(f"Found {len(response)} open orders")
        return response
