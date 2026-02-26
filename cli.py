import os
import sys
import logging
import click
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Setup logging before anything else
from bot.logging_config import setup_logging
setup_logging()

from bot.client import BinanceClient
from bot.orders import OrderManager

logger = logging.getLogger(__name__)
__version__ = "1.0.0"

@click.command()
@click.option('--symbol', required=True, help='Trading pair (e.g., BTCUSDT)', type=str)
@click.option('--side', required=True, help='BUY or SELL', type=click.Choice(['BUY', 'SELL'], case_sensitive=False))
@click.option('--order-type', 'order_type', required=True, help='MARKET or LIMIT', type=click.Choice(['MARKET', 'LIMIT'], case_sensitive=False))
@click.option('--quantity', required=True, help='Order quantity', type=float)
@click.option('--price', default=None, help='Limit price (required for LIMIT orders)', type=float)
@click.option('--dry-run', is_flag=True, default=False, help='Simulate without placing real order')
@click.option('--confirm', is_flag=True, default=False, help='Skip volatility warning confirmation')
@click.version_option(version=__version__, prog_name='Trading Bot')
def place_order(symbol, side, order_type, quantity, price, dry_run, confirm):
    """
    Place a market or limit order on Binance Futures Testnet.
    
    Examples:
        \b
        # Market order
        python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.1
        
        \b
        # Limit order
        python cli.py --symbol ETHUSDT --side SELL --order-type LIMIT --quantity 1.0 --price 2000
        
        \b
        # Dry-run (simulate)
        python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.1 --dry-run
    """
    
    try:
        # Initialize client and order manager
        client = BinanceClient()
        order_manager = OrderManager(client)
        
        # Place order
        result = order_manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            dry_run=dry_run,
            confirm_volatile=confirm
        )
        
        # Print result
        click.echo("\n" + "="*70)
        click.echo("ORDER RESULT")
        click.echo("="*70)
        
        if result['success']:
            click.secho(f"✓ {result['message']}", fg='green', bold=True)
            click.echo(f"Order ID: {result['order_id']}")
            click.echo(f"Status: {result['status']}")
            
            if result['response']:
                response = result['response']
                click.echo(f"Executed Qty: {response.get('executedQty', 'N/A')}")
                if 'avgPrice' in response:
                    click.echo(f"Avg Price: {response['avgPrice']}")
        else:
            click.secho(f"✗ {result['message']}", fg='red', bold=True)
            click.echo(f"Status: {result['status']}")
        
        click.echo("="*70 + "\n")
        
        # Exit with appropriate code
        sys.exit(0 if result['success'] else 1)
    
    except Exception as e:
        click.secho(f"✗ Error: {e}", fg='red', bold=True)
        logger.exception("Unhandled exception in CLI")
        sys.exit(1)

if __name__ == '__main__':
    place_order()