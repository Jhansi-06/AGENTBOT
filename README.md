# Binance Futures Trading Bot

A robust, clean, and production-ready Python 3 command-line application designed to interact with the **Binance Futures Testnet (USDT-M)** to place market and limit orders. This application adheres to clean architecture principles, featuring decoupled layers, thorough validation, comprehensive structured logging, and custom exception handling.

---

## Features

- **Order Types Supported**: Places `MARKET` and `LIMIT` orders on the Binance Futures Testnet.
- **Side Support**: Supports both `BUY` and `SELL` sides.
- **Enhanced CLI**: Interactive, descriptive command-line interface built with `Typer` featuring colored success/failure notifications, validation indicators, and user-friendly error messages.
- **Input Validation**: Strict client-side validation rules covering missing inputs, non-positive bounds, and types before sending any network request.
- **Decoupled Architecture**: Clean division between the command-line entry layer (`cli.py`), validators, orders business logic, exception mapping, configuration, and API connections.
- **Structured Logging**: Logs API payloads, raw responses, exceptions, and operational flow in a standard pipe-separated format to both standard console and daily rotating file.
- **Contained Exceptions**: Avoids presenting raw python tracebacks to end users on common network/API/configuration failures, showing human-readable prompts instead.

---

## Project Structure

The project has been organized with clear separation of concerns directly in the root workspace:

```
AgentBot/
│
├── bot/
│   ├── __init__.py          # Bot package initializer
│   ├── client.py            # API connection layer wrapping python-binance calls
│   ├── orders.py            # Reusable Order Service layer and summary printing
│   ├── validators.py        # Input rules validator for quantity, side, price
│   ├── logging_config.py    # Log configurations (console + file logger)
│   ├── exceptions.py        # Custom exceptions class mapping hierarchy
│   └── config.py            # Environment credentials parsing and validation
│
├── logs/
│   └── trading_bot.log      # Persistent application logs from real/mock runs
│
├── scratch/
│   └── test_api.py          # Diagnostic script to test keys and endpoints
│
├── cli.py                   # Typer CLI script entrypoint
├── .env.example             # Template for credentials
├── README.md                # Project documentation
├── requirements.txt         # Package dependencies
└── .gitignore               # Ignored Git structures
```

---

## Prerequisites

- Python `3.8` or newer (Tested and fully compatible with **Python 3.13.5**).
- A valid internet connection.
- Binance Futures Testnet Account credentials (API Key and Secret).

---

## Setup Instructions

### 1. Installation Steps

Install the required Python packages from `requirements.txt`:

```bash
# Create a virtual environment (recommended)
python -m venv .venv

# Activate the virtual environment
# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# On Windows Command Prompt:
.venv\Scripts\activate.bat
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. How to Obtain Binance Futures Testnet API Keys

1. Navigate to the [Binance Futures Testnet portal](https://testnet.binancefuture.com) in your browser.
2. Log in using your existing Binance account, or register a new mock account using Google/Email.
3. Once logged in, locate the **Mock Trading** page (usually defaults upon testnet login).
4. Scroll to the bottom or locate the **API Key** tab in your mock trading dashboard.
5. Click **Create API Key**.
6. Securely copy the generated **API Key** and **Secret Key**. 
   *(Note: The secret key is only visible upon creation, so store it somewhere safe immediately.)*

### 3. Environment Variable Setup

In the root of the project, copy the `.env.example` file and name it `.env`:

```bash
cp .env.example .env
```

Open the `.env` file and replace the placeholder values with your obtained testnet API keys:

```ini
BINANCE_API_KEY=your_actual_testnet_api_key
BINANCE_API_SECRET=your_actual_testnet_api_secret
```

---

## How to Run Examples

Below are examples of how to run the CLI to place orders. Run these commands directly from the root workspace directory.

### 1. Example MARKET Order
To place a Market Buy order for 0.001 BTC:

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

### 2. Example LIMIT Order
To place a Limit Buy order for 0.001 BTC at a price of 60,000 USDT (using a low price to ensure it doesn't immediately fill):

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type LIMIT --quantity 0.001 --price 60000
```

---

## Running Verification & Diagnostic Tests

### 1. Mock Order Verification
If you do not have API keys configured yet and want to verify the entire system end-to-end (validation, formatting, logging configuration, and console layouts), you can run:

```bash
python run_mock_orders.py
```
This script patches the underlying Binance API requests, simulates successful order execution, and writes mock results to `logs/trading_bot.log`.

### 2. API Key & Endpoint Diagnostics
To verify that your `.env` API credentials have the correct permissions and can successfully communicate with private endpoints, run:

```bash
python scratch/test_api.py
```
This runs a public `ping` endpoint and a private `futures_account_balance` query, confirming authentication validity.

---

## Verifying Order History on Binance Futures Testnet

Once you successfully place real orders through the CLI, you can verify their state and history:

1. Open your browser and navigate to the [Binance Futures Testnet portal](https://testnet.binancefuture.com).
2. Log in to your mock trading account.
3. Scroll down below the charts to locate the trading dashboard tabs.
4. **For LIMIT Orders**:
   - Click the **Open Orders** tab.
   - If the price was set below the current market price (e.g. `60000`), you will see the active `LIMIT BUY` order listed with its Order ID, Symbol, Quantity, and Status `NEW`.
5. **For MARKET Orders** (or filled limit orders):
   - Click the **Order History** tab.
   - You will see the executed order listed with its Order ID, execution status (`FILLED`), total filled amount, and average filled price.
   - Click the **Transaction History** or **Trade History** tabs to check details like executed fee and exact timestamps.

---

## Logging Information

The bot writes structured logs to both the console and a file under the `logs/` directory.

- **Log File path**: `logs/trading_bot.log`
- **Rotation**: Automatically rotates at 5MB, keeping up to 3 archives.
- **Log Format**: `YYYY-MM-DD HH:MM:SS | LEVEL | module | message`

---

## Assumptions

1. **Leverage and Margins**: This tool places orders directly onto the USDT-M Futures account. It assumes that you have sufficient balance in your Testnet USDT Futures account, and that your symbol leverage setting supports the quantity requested.
2. **Order Constraints**: The symbol must be active on Binance Futures, and the quantity/price values must adhere to the exchange's minimum tick size, lot size, and notional rules.
3. **Time-in-Force**: For LIMIT orders, the Time-in-Force instruction is defaulted to `GTC` (Good 'Til Cancelled).

---

## Troubleshooting Tips

- **API Error `Invalid API-key, IP, or permissions` (Code -2015)**: 
  - Double check your `.env` keys. Ensure they are the *Futures Testnet* keys, and not Spot Testnet or Mainnet keys.
  - Make sure **Enable Futures** is checked under the permissions of your generated API key.
- **Traceback printed in console**: The application suppresses traceback logs from ordinary users. If you see a traceback, check standard error output or look inside `logs/trading_bot.log` for the detailed stack trace.
- **Connection timeouts**: If connection fails with a `NetworkError`, verify your local internet connection or check if the Binance API endpoints are down.
