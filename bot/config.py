import os
from pathlib import Path
from dotenv import load_dotenv
from bot.exceptions import ConfigurationError

# Load environment variables from the root of the project
# This ensures it finds the .env file even if executed from outside the directory
project_root = Path(__file__).resolve().parent.parent
env_path = project_root / ".env"
load_dotenv(dotenv_path=env_path)

BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "").strip()
BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET", "").strip()


def validate_config() -> None:
    """Validates that .env file exists and contains all required keys.
    
    Raises:
        ConfigurationError: If .env is missing or required keys are empty.
    """
    if not env_path.exists():
        raise ConfigurationError(
            f"The .env file was not found in the project root ({project_root}). "
            "Please copy .env.example to .env and fill in your keys."
        )

    if not BINANCE_API_KEY:
        raise ConfigurationError(
            "BINANCE_API_KEY is missing or empty in your .env file."
        )
    if not BINANCE_API_SECRET:
        raise ConfigurationError(
            "BINANCE_API_SECRET is missing or empty in your .env file."
        )
