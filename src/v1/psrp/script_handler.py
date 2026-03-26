from pathlib import Path
from typing import Any, Dict

from jinja2 import Template
from pypsrp.client import Client
from t.schemas import OperationResponse

from .constants import PSRP_PASSWORD, PSRP_SERVER, PSRP_USER, SCRIPTS_PATH


def init_psrp_client(psrp_server: str):
    return Client(
        server=psrp_server,
        username=PSRP_USER,
        password=PSRP_PASSWORD,
        ssl=False,
    )


def _escape_quotes(text: str) -> str:
    return text.replace("'", "''")


def escape_kwargs(**kwargs):
    escaped: Dict[str, Any] = {}
    for key, value in kwargs.items():
        # If it's a string → escape the quotes.
        if isinstance(value, str):
            escaped[key] = _escape_quotes(value)

        # Otherwise keep the original Python object.
        else:
            escaped[key] = value
    return escaped


def generate_script(resource: str, script: str, **kwargs):
    if not Path(f"{SCRIPTS_PATH}/{resource}").is_dir():
        raise FileNotFoundError(f"Resource scripts directory '{resource}' wasn`t found")
    if not Path(f"{SCRIPTS_PATH}/{resource}/{script}").is_file():
        raise FileNotFoundError(
            f"Script {script} wasn`t found in the '{resource}' resource scripts directory"
        )

    script_file = open(f"{SCRIPTS_PATH}/{resource}/{script}", "r", encoding="utf-8-sig")
    template = Template(script_file.read())
    escaped_kwargs = escape_kwargs(**kwargs)

    return template.render(**escaped_kwargs)

def execute_script(
    resource: str, script: str, psrp_server: str = PSRP_SERVER, **kwargs
) -> OperationResponse:
    script = generate_script(resource=resource, script=script, **kwargs)

    psrp_client = init_psrp_client(psrp_server)

    output, streams, hadErrors = psrp_client.execute_ps(script)

    if hadErrors:
        raise Exception(output)
    else:
        return OperationResponse(
            return_code=200, status="success", stdout=output, status_code=200
        )
