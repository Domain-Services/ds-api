# src/config.py   (or any name you like)
from pathlib import Path
from dotenv import load_dotenv

# Resolve the location of the .env file relative to the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]   # <‑‑ adjust if needed
load_dotenv(dotenv_path=PROJECT_ROOT / ".env", override=True)