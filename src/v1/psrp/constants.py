import os

from dotenv import load_dotenv

load_dotenv()

SCRIPTS_PATH = "src/v1/powershell_scripts"
PSRP_SERVER = os.getenv("PSRP_SERVER")
PSRP_USER = os.getenv("PSRP_USER")
PSRP_PASSWORD = os.getenv("PSRP_PASSWORD")

assert PSRP_SERVER is not None
assert PSRP_PASSWORD is not None
assert PSRP_USER is not None
