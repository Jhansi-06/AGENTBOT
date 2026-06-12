class TradingBotError(Exception):
    """Base exception for all errors in the Binance Futures Trading Bot."""
    pass


class ValidationError(TradingBotError):
    """Exception raised for invalid user input or parameters."""
    pass


class ConfigurationError(TradingBotError):
    """Exception raised when there is an issue with configuration or environment variables."""
    pass


class BinanceClientError(TradingBotError):
    """Exception raised for errors returned directly by the Binance API.
    
    Attributes:
        message -- explanation of the error
        code -- Binance specific error code (e.g., -1121)
        status_code -- HTTP status code (e.g., 400)
    """
    def __init__(self, message: str, code: int = -1, status_code: int = -1):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code

    def __str__(self) -> str:
        return f"[Code {self.code}] {self.message} (HTTP {self.status_code})"


class NetworkError(TradingBotError):
    """Exception raised for connection timeouts, DNS, or TCP errors."""
    pass
