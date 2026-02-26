import pytest
from bot.validators import (
    validate_symbol, validate_side, validate_order_type,
    validate_quantity, validate_price, validate_all
)

class TestValidateSymbol:
    def test_valid_symbol(self):
        assert validate_symbol("BTCUSDT") == True
        assert validate_symbol("ETHUSDT") == True
    
    def test_invalid_format(self):
        with pytest.raises(ValueError, match="Invalid symbol"):
            validate_symbol("BTC")
        with pytest.raises(ValueError):
            validate_symbol("BTCUSD")
    
    def test_empty_symbol(self):
        with pytest.raises(ValueError, match="empty"):
            validate_symbol("")

class TestValidateSide:
    def test_valid_side(self):
        assert validate_side("BUY") == True
        assert validate_side("SELL") == True
    
    def test_invalid_side(self):
        with pytest.raises(ValueError, match="Invalid side"):
            validate_side("LONG")

class TestValidateQuantity:
    def test_valid_quantity(self):
        assert validate_quantity(0.1) == True
        assert validate_quantity(1.5) == True
    
    def test_zero_quantity(self):
        with pytest.raises(ValueError, match="positive"):
            validate_quantity(0)
    
    def test_negative_quantity(self):
        with pytest.raises(ValueError, match="positive"):
            validate_quantity(-1)

class TestValidatePrice:
    def test_market_order_no_price(self):
        assert validate_price(None, "MARKET") == True
    
    def test_limit_order_with_price(self):
        assert validate_price(42000, "LIMIT") == True
    
    def test_limit_order_no_price(self):
        with pytest.raises(ValueError, match="required"):
            validate_price(None, "LIMIT")

class TestValidateAll:
    def test_valid_market_order(self):
        result = validate_all("BTCUSDT", "BUY", "MARKET", 0.1)
        assert result['valid'] == True
        assert result['symbol'] == "BTCUSDT"
    
    def test_valid_limit_order(self):
        result = validate_all("ETHUSDT", "SELL", "LIMIT", 1.0, 2000)
        assert result['valid'] == True