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


# PowerShell also treats the Unicode single-quote homoglyphs (U+2018 U+2019 U+201A
# U+201B) as string delimiters, so an ASCII-only escape lets one of them close a
# '{{ ... }}' literal and inject arbitrary PowerShell. Normalise them to ASCII ' first,
# then double every ' — so the breakout characters become escaped literals. (Verified:
# a value like "x’; <code>; #" executes <code> without this normalisation.)
_SINGLE_QUOTE_HOMOGLYPHS = "‘’‚‛"


def _escape_quotes(text: str) -> str:
    for homoglyph in _SINGLE_QUOTE_HOMOGLYPHS:
        text = text.replace(homoglyph, "'")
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
