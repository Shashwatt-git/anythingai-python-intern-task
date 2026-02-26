import logging
from bot.client import BinanceClient
from bot.validators import validate_all
from bot.risk_manager import RiskManager

logger = logging.getLogger(__name__)

class OrderManager:
    """Orchestrates order placement with validation and risk checks."""
    
    def __init__(self, client: BinanceClient):
        self.client = client
        self.risk_manager = RiskManager(client)
        self.order_history = []
    
    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, 
                    price: float = None, dry_run: bool = False, confirm_volatile: bool = False):
        """
        Place an order with full validation and risk checks.
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            order_type: MARKET or LIMIT
            quantity: Order size
            price: Price (required for LIMIT)
            dry_run: If True, simulate without placing real order
            confirm_volatile: If True, override volatility warning
        
        Returns:
            {
                "success": bool,
                "order_id": int or None,
                "status": str,
                "message": str,
                "response": dict
            }
        """
        
        logger.info(f"\n{'='*60}")
        logger.info(f"ORDER PLACEMENT REQUEST")
        logger.info(f"{'='*60}")
        
        # Step 1: Validate inputs
        try:
            validated = validate_all(symbol, side, order_type, quantity, price)
            logger.info(f"✓ Input validation passed")
        except ValueError as e:
            logger.error(f"✗ Validation failed: {e}")
            return {
                "success": False,
                "order_id": None,
                "status": "VALIDATION_FAILED",
                "message": str(e),
                "response": None
            }
        
        # Step 2: Risk check
        if not confirm_volatile:
            is_safe = self.risk_manager.pre_order_check(validated['symbol'])
            if not is_safe:
                return {
                    "success": False,
                    "order_id": None,
                    "status": "HIGH_VOLATILITY",
                    "message": "Market is volatile. Use --confirm flag to override.",
                    "response": None
                }
        
        # Step 3: Dry-run mode
        if dry_run:
            logger.info(f"[DRY-RUN MODE] Would place {side} {order_type} order")
            logger.info(f"[DRY-RUN] Symbol: {validated['symbol']}, Qty: {validated['quantity']}")
            return {
                "success": True,
                "order_id": "SIM_12345",
                "status": "SIM_FILLED",
                "message": "[SIMULATED] Order would be placed successfully",
                "response": None
            }
        
        # Step 4: Place actual order
        try:
            if order_type.upper() == "MARKET":
                response = self.client.place_market_order(
                    validated['symbol'], validated['side'], validated['quantity']
                )
            else:  # LIMIT
                response = self.client.place_limit_order(
                    validated['symbol'], validated['side'], validated['quantity'], validated['price']
                )
            
            # Store in history
            self.order_history.append(response)
            
            return {
                "success": True,
                "order_id": response.get('orderId'),
                "status": response.get('status'),
                "message": f"✓ {order_type} order placed successfully",
                "response": response
            }
        
        except Exception as e:
            logger.error(f"✗ Order placement failed: {e}")
            return {
                "success": False,
                "order_id": None,
                "status": "API_ERROR",
                "message": str(e),
                "response": None
            }