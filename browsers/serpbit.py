"""Serpbit Browser API -- https://serpbit.com/browser-api/

Hosted headful Chrome with a residential exit per session; CAPTCHAs
(Turnstile, reCAPTCHA v2) are solved on their own.
Requires: SERPBIT_API_KEY env var.

The session opens when the client connects to the connect URL and ends when
it disconnects, so there is no session to create or delete here.
"""

import os
from urllib.parse import urlencode

CONNECT_URL = "wss://connect.serpbit.com/"


async def connect() -> str:
    query = {"key": os.environ["SERPBIT_API_KEY"], "country": os.environ.get("SERPBIT_COUNTRY", "us")}
    return f"{os.environ.get('SERPBIT_CONNECT_URL', CONNECT_URL)}?{urlencode(query)}"


async def disconnect() -> None:
    return None
