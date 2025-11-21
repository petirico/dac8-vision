import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# App Configuration
USE_MOCK_DATA = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
# New: Explicitly control DB mocking separately if needed, defaults to USE_MOCK_DATA
USE_MOCK_DB = os.getenv("USE_MOCK_DB", str(USE_MOCK_DATA)).lower() == "true"
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

# Google Sheets Configuration
GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME", "DAC8 Vision Database")
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID", "")
GOOGLE_KEY_PATH = os.getenv("GOOGLE_KEY_PATH", "key.json")

# API Keys
ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY", "")
POLYGONSCAN_API_KEY = os.getenv("POLYGONSCAN_API_KEY", "")
BSCSCAN_API_KEY = os.getenv("BSCSCAN_API_KEY", "")
ARBISCAN_API_KEY = os.getenv("ARBISCAN_API_KEY", "")
MORALIS_API_KEY = os.getenv("MORALIS_API_KEY", "")

COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY", "")
CRYPTOCOMPARE_API_KEY = os.getenv("CRYPTOCOMPARE_API_KEY", "")

# Report Settings
REPORT_LOGO_URL = os.getenv("REPORT_LOGO_URL", "")
REPORT_FOOTER_TEXT = os.getenv("REPORT_FOOTER_TEXT", "DAC8 Vision Compliance Report")
