
import logging
from binance.um_futures import UMFutures
from binance.exceptions import BinanceAPIException, BinanceOrderException
import os

logger = logging.getLogger(__name__)

class BinanceClient:
    """Wrapper around Binance Futures client for testnet."""
    
    def __init__(self):
        """Initialize client with testnet credentials from .env"""
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.api_secret = os.getenv('BINANCE_API_SECRET')
        
        if not self.api_key or not self.api_secret:
            raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env")
        
        # Initialize UM Futures client pointing to testnet
        self.client = UMFutures(
            key=self.api_key,
            secret=self.api_secret,
            base_url="https://testnet.binancefuture.com"
        )
        logger.info("✓ Binance Testnet client initialized")
    
    def place_market_order(self, symbol: str, side: str, quantity: float):
        """Place a market order (executes immediately at best available price)."""
        logger.info(f"Placing MARKET order: {side} {quantity} {symbol}")
        try:
            response = self.client.new_order(
                symbol=symbol,
                side=side,
                type="MARKET",
                quantity=quantity
            )
            logger.info(f"Market order response: {response}")
            return response
        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(f"Order placement failed: {e}")
            raise
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float):
        """Place a limit order (waits until price is reached)."""
        logger.info(f"Placing LIMIT order: {side} {quantity} {symbol} @ {price}")
        try:
            response = self.client.new_order(
                symbol=symbol,
                side=side,
                type="LIMIT",
                quantity=quantity,
                price=price,
                timeInForce="GTC"  # Good Till Cancel
            )
            logger.info(f"Limit order response: {response}")
            return response
        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(f"Order placement failed: {e}")
            raise
    
    def get_ticker(self, symbol: str):
        """Fetch current ticker data (price, volume, volatility info)."""
        try:
            ticker = self.client.ticker_24hr(symbol=symbol)
            return ticker
        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(f"Failed to fetch ticker for {symbol}: {e}")
            return None
    
    def get_order_status(self, symbol: str, order_id: int):
        """Check the status of an existing order."""
        try:
            order = self.client.query_order(symbol=symbol, orderId=order_id)
            return order
        except (BinanceAPIException, BinanceOrderException) as e:
            logger.error(f"Failed to query order {order_id}: {e}")
            return None