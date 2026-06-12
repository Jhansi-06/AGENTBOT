import os
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

# Load env keys
load_dotenv()

key = os.getenv("BINANCE_API_KEY", "").strip()
secret = os.getenv("BINANCE_API_SECRET", "").strip()

print(f"Loaded API Key: '{key[:5]}...{key[-5:]}' (Length: {len(key)})")
print(f"Loaded API Secret: '{secret[:5]}...{secret[-5:]}' (Length: {len(secret)})")

# Initialize client
client = Client(key, secret, testnet=True)
client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"

try:
    print("Testing futures_ping()...")
    ping_res = client.futures_ping()
    print("futures_ping() succeeded:", ping_res)
    
    print("\nTesting futures_account_balance()...")
    balance = client.futures_account_balance()
    print("futures_account_balance() succeeded. Total items:", len(balance))
    if balance:
        print("First balance item:", balance[0])
except BinanceAPIException as e:
    print(f"\nBinanceAPIException: Code={e.code}, Message='{e.message}', HTTP Status={e.status_code}")
except Exception as e:
    print("\nUnexpected exception:", str(e))
