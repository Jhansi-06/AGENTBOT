import logging
from typing import Any, Dict, Optional
from bot.client import BinanceFuturesClient

logger = logging.getLogger(__name__)


class OrderService:
    """Service layer responsible for constructing payload data and organizing execution results."""

    def __init__(self, client: BinanceFuturesClient) -> None:
        """Initializes the OrderService with the client wrapper.
        
        Args:
            client: An instance of BinanceFuturesClient.
        """
        self.client = client

    def execute_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None
    ) -> Dict[str, Any]:
        """Orchestrates order summary printing, API submission, response parsing, and final result output.
        
        Args:
            symbol: Trading pair symbol (e.g. BTCUSDT).
            side: Order side (BUY/SELL).
            order_type: Order type (MARKET/LIMIT).
            quantity: Order quantity.
            price: Order price (if LIMIT).
            
        Returns:
            A structured dictionary representing the placed order results.
        """
        # 1. Output the Pre-Execution summary to console
        self.print_request_summary(symbol, side, order_type, quantity, price)

        # 2. Forward order placement request to client layer
        response = self.client.place_futures_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price
        )

        # 3. Parse and normalize the response payload
        result = self.parse_response(response)

        # 4. Output the Post-Execution summary to console
        self.print_response_summary(result)

        return result

    def print_request_summary(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str]
    ) -> None:
        """Prints the pre-execution Order Request Summary to standard output."""
        price_display = price if (price and order_type.upper() == "LIMIT") else "N/A"
        
        summary = (
            "\n================================\n"
            "ORDER REQUEST SUMMARY\n"
            "=====================\n\n"
            f"Symbol      : {symbol.upper()}\n"
            f"Side        : {side.upper()}\n"
            f"Order Type  : {order_type.upper()}\n"
            f"Quantity    : {quantity}\n"
            f"Price       : {price_display}\n"
            "=================\n"
        )
        print(summary)

    def parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Parses raw API response parameters and computes the average execution price.
        
        Args:
            response: Dict representing raw JSON from the Binance API response.
            
        Returns:
            A dictionary containing: order_id, status, executed_qty, average_price.
        """
        order_id = str(response.get("orderId", "N/A"))
        status = str(response.get("status", "N/A"))
        
        # 'executedQty' is generally the filled quantity for futures orders
        # fallback to 'cumQty' if missing
        executed_qty = str(response.get("executedQty", response.get("cumQty", "0")))

        # Get average price from API response, fallback to 0.0 if not populated
        avg_price_raw = response.get("avgPrice", "0.0")
        try:
            average_price = float(avg_price_raw)
        except (ValueError, TypeError):
            average_price = 0.0

        # Calculate average price if avgPrice is returned as 0.0 (e.g. for unfilled/new LIMIT orders or API limits)
        # using: cumulative quote quantity filled / executed quantity
        if average_price == 0.0:
            try:
                cum_quote = float(response.get("cumQuote", "0.0"))
                exec_qty_val = float(executed_qty)
                if exec_qty_val > 0.0:
                    average_price = cum_quote / exec_qty_val
                else:
                    # If quantity executed is 0 (i.e. order status is NEW), average execution price is 0.0.
                    # We can fallback to the LIMIT order price if it was set so we show the limit price.
                    # Otherwise we display 0.0.
                    average_price = float(response.get("price", "0.0"))
            except (ValueError, TypeError):
                pass

        return {
            "order_id": order_id,
            "status": status,
            "executed_qty": executed_qty,
            "average_price": average_price
        }

    def print_response_summary(self, result: Dict[str, Any]) -> None:
        """Prints the post-execution Order Response to standard output."""
        avg_price = result["average_price"]
        
        # Format average price
        if avg_price > 0.0:
            avg_price_display = f"{avg_price:.2f}"
        else:
            avg_price_display = "0.00"

        summary = (
            "\n================================\n"
            "ORDER RESPONSE\n"
            "==============\n\n"
            f"Order ID       : {result['order_id']}\n"
            f"Status         : {result['status']}\n"
            f"Executed Qty   : {result['executed_qty']}\n"
            f"Average Price  : {avg_price_display}\n"
            "==========================\n"
        )
        print(summary)
