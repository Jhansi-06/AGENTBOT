import sys
from typing import Optional
import typer

from bot.client import BinanceFuturesClient
from bot.config import BINANCE_API_KEY, BINANCE_API_SECRET, validate_config
from bot.exceptions import (
    BinanceClientError,
    ConfigurationError,
    NetworkError,
    TradingBotError,
    ValidationError,
)
from bot.logging_config import setup_logging
from bot.orders import OrderService
from bot.validators import validate_order_params


def place_order(
    symbol: str = typer.Option(
        ...,
        "--symbol",
        help="The trading pair symbol (e.g., BTCUSDT). Must not be empty.",
        show_default=False,
    ),
    side: str = typer.Option(
        ...,
        "--side",
        help="Order side: BUY or SELL.",
        show_default=False,
    ),
    order_type: str = typer.Option(
        ...,
        "--order-type",
        help="Order type: MARKET or LIMIT.",
        show_default=False,
    ),
    quantity: str = typer.Option(
        ...,
        "--quantity",
        help="Order quantity. Must be numeric and greater than zero.",
        show_default=False,
    ),
    price: Optional[str] = typer.Option(
        None,
        "--price",
        help="Order price. Mandatory only if order-type is LIMIT. Must be greater than zero.",
        show_default=False,
    ),
) -> None:
    """Places a MARKET or LIMIT order on the Binance Futures Testnet (USDT-M)."""
    # 1. Initialize logging
    logger = setup_logging()
    
    logger.info(
        f"CLI request received - Symbol: {symbol}, Side: {side}, "
        f"Type: {order_type}, Qty: {quantity}, Price: {price if price else 'N/A'}"
    )

    try:
        # 2. Perform validations
        validate_order_params(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

        # 3. Validate credentials in env
        validate_config()

        # 4. Instantiate API client and order service layers
        client = BinanceFuturesClient(
            api_key=BINANCE_API_KEY, api_secret=BINANCE_API_SECRET
        )
        order_service = OrderService(client=client)

        # 5. Execute order
        order_service.execute_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

        # 6. Success message formatted beautifully
        typer.secho(
            "\n[SUCCESS] Order placed successfully on Binance Futures Testnet!",
            fg=typer.colors.GREEN,
            bold=True,
        )

    except ValidationError as e:
        typer.secho(f"\n[VALIDATION ERROR] {str(e)}", fg=typer.colors.RED, bold=True)
        logger.error(f"Order placement aborted due to Validation Error: {str(e)}")
        sys.exit(1)

    except ConfigurationError as e:
        typer.secho(f"\n[CONFIGURATION ERROR] {str(e)}", fg=typer.colors.RED, bold=True)
        typer.secho(
            "Please ensure you have configured BINANCE_API_KEY and BINANCE_API_SECRET in your .env file.",
            fg=typer.colors.YELLOW,
        )
        logger.error(f"Order placement aborted due to Configuration Error: {str(e)}")
        sys.exit(1)

    except NetworkError as e:
        typer.secho(f"\n[NETWORK ERROR] {str(e)}", fg=typer.colors.RED, bold=True)
        typer.secho(
            "Failed to communicate with Binance Futures Testnet. Check your internet connection.",
            fg=typer.colors.YELLOW,
        )
        logger.error(f"Order placement failed due to Network Error: {str(e)}")
        sys.exit(1)

    except BinanceClientError as e:
        typer.secho(f"\n[BINANCE API ERROR] {str(e)}", fg=typer.colors.RED, bold=True)
        logger.error(f"Order placement failed due to Binance API Error: {str(e)}")
        sys.exit(1)

    except TradingBotError as e:
        typer.secho(f"\n[TRADING BOT ERROR] {str(e)}", fg=typer.colors.RED, bold=True)
        logger.error(f"Order placement failed due to Bot Error: {str(e)}")
        sys.exit(1)

    except Exception as e:
        typer.secho("\n[ERROR] An unexpected error occurred.", fg=typer.colors.RED, bold=True)
        typer.secho(f"Details: {str(e)}", fg=typer.colors.RED)
        logger.exception(f"Unexpected runtime failure in CLI: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    typer.run(place_order)
