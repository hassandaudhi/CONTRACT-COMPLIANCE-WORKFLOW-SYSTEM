import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
MODEL_NAME: str = os.getenv("MODEL_NAME", "gemini-1.5-pro")
RISK_THRESHOLD: int = int(os.getenv("RISK_THRESHOLD", "70"))

if not GOOGLE_API_KEY:
    raise ValueError(
        "GOOGLE_API_KEY is not set. "
        "Create a .env file based on .env.example and add your API key."
    )
