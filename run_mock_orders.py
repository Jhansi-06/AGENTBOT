import sys
from unittest.mock import patch

from bot.client import BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import OrderService


def run_mocks() -> None:
    # 1. Initialize logging
    logger = setup_logging()
    logger.info("Starting verification run with mocked Binance API responses...")

    # Instantiate the client wrapper with mock keys
    client = BinanceFuturesClient(api_key="mock_api_key", api_secret="mock_api_secret")
    order_service = OrderService(client=client)

    # ==========================================
    # 1. MARKET ORDER EXECUTION
    # ==========================================
    market_response = {
        "orderId": 123456789,
        "symbol": "BTCUSDT",
        "status": "FILLED",
        "executedQty": "0.001",
        "avgPrice": "108500.25",
        "cumQty": "0.001",
        "cumQuote": "108.50025",
        "price": "0.00",
        "type": "MARKET",
        "side": "BUY",
    }

    logger.info("Triggering Mock MARKET BUY Order Execution...")
    
    # Patch the underlying python-binance client's futures_create_order method
    with patch.object(client.client, "futures_create_order", return_value=market_response):
        print("\n=== RUNNING MOCK MARKET ORDER ===")
        order_service.execute_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity="0.001"
        )
        print("=================================\n")

    # ==========================================
    # 2. LIMIT ORDER EXECUTION
    # ==========================================
    limit_response = {
        "orderId": 987654321,
        "symbol": "BTCUSDT",
        "status": "NEW",
        "executedQty": "0.000",
        "avgPrice": "0.00",
        "cumQty": "0.000",
        "cumQuote": "0.00",
        "price": "120000.00",
        "type": "LIMIT",
        "side": "SELL",
        "timeInForce": "GTC",
    }

    logger.info("Triggering Mock LIMIT SELL Order Execution...")
    
    # Patch the underlying python-binance client's futures_create_order method
    with patch.object(client.client, "futures_create_order", return_value=limit_response):
        print("\n=== RUNNING MOCK LIMIT ORDER ===")
        order_service.execute_order(
            symbol="BTCUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity="0.001",
            price="120000"
        )
        print("================================\n")

    logger.info("Verification run with mocked API finished successfully.")


if __name__ == "__main__":
    run_mocks()
