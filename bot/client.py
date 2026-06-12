import logging
from typing import Any, Dict, Optional
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from bot.exceptions import BinanceClientError, NetworkError, ConfigurationError

logger = logging.getLogger(__name__)


class BinanceFuturesClient:
    """A wrapper for interacting with the Binance Futures Testnet (USDT-M) API."""

    def __init__(self, api_key: str, api_secret: str) -> None:
        """Initializes the Binance client.
        
        Args:
            api_key: The Binance API Key.
            api_secret: The Binance API Secret.
            
        Raises:
            ConfigurationError: If key or secret is missing.
        """
        if not api_key or not api_secret:
            raise ConfigurationError("Binance API Key and Secret must be provided.")

        self.api_key = api_key
        self.api_secret = api_secret
        
        try:
            logger.info("Initializing Binance Client with Futures Testnet endpoint...")
            # Setting testnet=True points python-binance client to testnet URLs
            self.client = Client(api_key, api_secret, testnet=True)
            # Explicitly override the futures URL to ensure USDT-M Testnet is targeted
            self.client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"
            logger.info("Binance client initialized successfully.")
        except Exception as e:
            logger.exception("Failed to initialize Binance API client.")
            raise ConfigurationError(f"Failed to initialize Binance API client: {str(e)}")

    def place_futures_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """Sends a request to place an order on the Binance Futures Testnet.
        
        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT).
            side: Order side (BUY or SELL).
            order_type: Order type (MARKET or LIMIT).
            quantity: Order quantity.
            price: Order price (mandatory for LIMIT).
            time_in_force: Time in Force instruction (e.g., GTC).
            
        Returns:
            A dictionary containing the API response.
            
        Raises:
            BinanceClientError: For API-level errors returned by Binance.
            NetworkError: For connection/timeout errors.
        """
        # Build payload parameters
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity,
        }

        if order_type.upper() == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        logger.info(
            f"Sending {order_type.upper()} {side.upper()} order for {quantity} {symbol.upper()} "
            f"(Price: {price if price else 'N/A'}) to Futures Testnet"
        )
        logger.debug(f"API Request Payload: {params}")

        try:
            # Send order request
            response = self.client.futures_create_order(**params)
            logger.info(f"API order placement succeeded. Order ID: {response.get('orderId')}")
            logger.debug(f"API Response Payload: {response}")
            return response
        except BinanceAPIException as e:
            # Handle Binance specific API response errors
            logger.error(f"Binance API Error occurred | Code: {e.code} | Message: {e.message}")
            raise BinanceClientError(
                message=e.message,
                code=e.code,
                status_code=e.status_code
            )
        except BinanceRequestException as e:
            # Handle network connection or socket errors
            logger.error(f"Binance request failed (network/timeout) | Details: {str(e)}")
            raise NetworkError(f"Network error connecting to Binance Futures API: {str(e)}")
        except Exception as e:
            # Catch all other exceptions
            logger.exception(f"Unexpected error when sending request to Binance Futures | Details: {str(e)}")
            raise BinanceClientError(f"Unexpected API client failure: {str(e)}")
stream_logger = logging.getLogger("urllib3")
stream_logger.setLevel(logging.WARNING)
