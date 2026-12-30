from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

APP_NAME = os.getenv("APP_NAME", "BankTest AI")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

FSD_PATH = BASE_DIR / os.getenv(
    "FSD_PATH",
    "documents/sample_fsd/fund_transfer_fsd.txt"
)

DATABASE_PATH = BASE_DIR / os.getenv("DATABASE_PATH", "banktest.db")

TEST_DATABASE_PATH = BASE_DIR / os.getenv(
    "TEST_DATABASE_PATH",
    "banktest_test.db"
)