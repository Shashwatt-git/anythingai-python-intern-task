import logging
import re

logger = logging.getLogger(__name__)

# Constants
VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
MIN_QUANTITY = 0.001
MIN_PRICE = 0.00001

def validate_symbol(symbol: str) -> bool:
    """Validate symbol format (e.g., BTCUSDT, ETHUSDT)."""
    if not symbol:
        raise ValueError("Symbol cannot be empty")
    
    # Symbol should be uppercase and end with USDT
    if not re.match(r"^[A-Z]+USDT$", symbol):
        raise ValueError(
            f"Invalid symbol '{symbol}'. "
            f"Expected format: BTCUSDT, ETHUSDT, etc. (uppercase, ends with USDT)"
        )
    
    if len(symbol) < 5:
        raise ValueError(f"Symbol '{symbol}' is too short")
    
    logger.debug(f"✓ Symbol validated: {symbol}")
    return True

def validate_side(side: str) -> bool:
    """Validate order side (BUY or SELL)."""
    if not side:
        raise ValueError("Side cannot be empty")
    
    side_upper = side.upper()
    if side_upper not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}"
        )
    
    logger.debug(f"✓ Side validated: {side_upper}")
    return True

def validate_order_type(order_type: str) -> bool:
    """Validate order type (MARKET or LIMIT)."""
    if not order_type:
        raise ValueError("Order type cannot be empty")
    
    order_type_upper = order_type.upper()
    if order_type_upper not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    
    logger.debug(f"✓ Order type validated: {order_type_upper}")
    return True

def validate_quantity(quantity: float) -> bool:
    """Validate order quantity (must be positive, above minimum)."""
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValueError(f"Quantity must be a number, got '{quantity}'")
    
    if qty <= 0:
        raise ValueError(f"Quantity must be positive, got {qty}")
    
    if qty < MIN_QUANTITY:
        raise ValueError(
            f"Quantity {qty} is below minimum ({MIN_QUANTITY}). "
            f"Binance USDT-M requires minimum notional of ~10 USDT."
        )
    
    logger.debug(f"✓ Quantity validated: {qty}")
    return True

def validate_price(price: float, order_type: str) -> bool:
    """Validate order price (required for LIMIT, optional for MARKET)."""
    order_type_upper = order_type.upper()
    
    if order_type_upper == "MARKET":
        logger.debug("✓ Price skipped for MARKET order (not required)")
        return True
    
    if price is None:
        raise ValueError("Price is required for LIMIT orders")
    
    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValueError(f"Price must be a number, got '{price}'")
    
    if p <= 0:
        raise ValueError(f"Price must be positive, got {p}")
    
    if p < MIN_PRICE:
        raise ValueError(
            f"Price {p} is below minimum ({MIN_PRICE})"
        )
    
    logger.debug(f"✓ Price validated: {p}")
    return True

def validate_all(symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> dict:
    """Validate all order parameters at once."""
    try:
        validate_symbol(symbol)
        validate_side(side)
        validate_order_type(order_type)
        validate_quantity(quantity)
        validate_price(price, order_type)
        
        logger.info("✓ All validations passed")
        return {
            "valid": True,
            "symbol": symbol.upper(),
            "side": side.upper(),
            "order_type": order_type.upper(),
            "quantity": float(quantity),
            "price": float(price) if price else None
        }
    except ValueError as e:
        logger.error(f"Validation failed: {e}")
        raise