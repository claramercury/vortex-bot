import os
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")

if not PROJECT_ID:
    raise RuntimeError(
        "GOOGLE_CLOUD_PROJECT no esta configurado. "
        "Copia .env.example a .env y configura tu proyecto de GCP."
    )

DEFAULT_MODEL = "gemini-2.0-flash"
FAST_MODEL = "gemini-2.0-flash-lite"
