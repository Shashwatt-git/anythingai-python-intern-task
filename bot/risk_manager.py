import logging
from bot.client import BinanceClient

logger = logging.getLogger(__name__)

class RiskManager:
    """Manages risk by checking market conditions before orders."""
    
    def __init__(self, client: BinanceClient):
        self.client = client
        self.volatility_threshold = 5.0  # Warn if >5% price change in 24h
    
    def check_market_volatility(self, symbol: str) -> dict:
        """
        Fetch market ticker data and assess volatility.
        
        Returns:
            {
                "volatile": bool,
                "price_change_percent": float,
                "current_price": float,
                "24h_high": float,
                "24h_low": float,
                "warning": str or None
            }
        """
        ticker = self.client.get_ticker(symbol)
        
        if not ticker:
            logger.warning(f"Could not fetch market data for {symbol}")
            return {"volatile": False, "warning": "Could not fetch market data"}
        
        try:
            price_change = float(ticker.get('priceChangePercent', 0))
            current_price = float(ticker.get('lastPrice', 0))
            high_24h = float(ticker.get('highPrice', 0))
            low_24h = float(ticker.get('lowPrice', 0))
            
            is_volatile = abs(price_change) > self.volatility_threshold
            
            result = {
                "volatile": is_volatile,
                "price_change_percent": price_change,
                "current_price": current_price,
                "24h_high": high_24h,
                "24h_low": low_24h,
                "warning": None
            }
            
            if is_volatile:
                direction = "up" if price_change > 0 else "down"
                result["warning"] = (
                    f"⚠️  MARKET ALERT: {symbol} moved {abs(price_change):.2f}% {direction} in 24h. "
                    f"Volatility is HIGH. Proceed with caution?"
                )
                logger.warning(result["warning"])
            else:
                logger.info(f"✓ Market stable: {symbol} {price_change:+.2f}% (24h)")
            
            return result
        
        except (KeyError, ValueError, TypeError) as e:
            logger.error(f"Error parsing ticker data: {e}")
            return {"volatile": False, "warning": f"Error fetching market data: {e}"}
    
    def pre_order_check(self, symbol: str) -> bool:
        """
        Full pre-order risk check.
        Returns True if safe to proceed, False if risky.
        """
        logger.info(f"Running pre-order risk checks for {symbol}...")
        
        volatility = self.check_market_volatility(symbol)
        
        if volatility["warning"]:
            logger.warning(volatility["warning"])
            return False  # User should confirm before proceeding
        
        return True