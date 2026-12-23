import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.ENV')

DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'database': os.getenv('DB_NAME'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'port': int(os.getenv('DB_PORT', '5432'))
}

COUNTRIES = [
    'Germany',
    'France',
    'Italy',
    'Austria',
    'Poland'
]

OPENSKY_CLIENT_ID = os.getenv('OPENSKY_CLIENT_ID', '')
OPENSKY_CLIENT_SECRET = os.getenv('OPENSKY_CLIENT_SECRET', '')

