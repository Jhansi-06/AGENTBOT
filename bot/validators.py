import logging
from typing import Optional
from bot.exceptions import ValidationError

logger = logging.getLogger(__name__)


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None
) -> None:
    """Validates input arguments for futures trading orders.
    
    Raises:
        ValidationError: If any validation rule is violated.
    """
    # 1. Validate symbol
    if not symbol or not symbol.strip():
        msg = "Symbol must not be empty."
        logger.error(f"Validation failed: {msg}")
        raise ValidationError(msg)

    # 2. Validate side
    side_upper = side.strip().upper()
    if side_upper not in {"BUY", "SELL"}:
        msg = f"Invalid order side: '{side}'. Must be either 'BUY' or 'SELL'."
        logger.error(f"Validation failed: {msg}")
        raise ValidationError(msg)

    # 3. Validate order type
    type_upper = order_type.strip().upper()
    if type_upper not in {"MARKET", "LIMIT"}:
        msg = f"Invalid order type: '{order_type}'. Must be either 'MARKET' or 'LIMIT'."
        logger.error(f"Validation failed: {msg}")
        raise ValidationError(msg)

    # 4. Validate quantity
    try:
        qty_val = float(quantity)
    except ValueError:
        msg = f"Quantity must be numeric, received: '{quantity}'"
        logger.error(f"Validation failed: {msg}")
        raise ValidationError(msg)

    if qty_val <= 0:
        msg = f"Quantity must be greater than zero, received: {qty_val}"
        logger.error(f"Validation failed: {msg}")
        raise ValidationError(msg)

    # 5. Validate price
    if type_upper == "LIMIT":
        if not price or not price.strip():
            msg = "Price is mandatory for LIMIT orders."
            logger.error(f"Validation failed: {msg}")
            raise ValidationError(msg)

        try:
            price_val = float(price)
        except ValueError:
            msg = f"Price must be numeric, received: '{price}'"
            logger.error(f"Validation failed: {msg}")
            raise ValidationError(msg)

        if price_val <= 0:
            msg = f"Price must be greater than zero, received: {price_val}"
            logger.error(f"Validation failed: {msg}")
            raise ValidationError(msg)
    else:
        # If it's a MARKET order, price is not needed. If it's passed, warn the user.
        if price and price.strip():
            logger.warning("Price parameter was provided for a MARKET order. It will be ignored.")
