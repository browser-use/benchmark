"""Serpbit Browser API -- https://serpbit.com/browser-api/

Hosted headful Chrome with a residential exit per session; CAPTCHAs
(Turnstile, reCAPTCHA v2) are solved on their own.
Requires: SERPBIT_API_KEY env var.

The session opens when the client connects to the connect URL and ends when
it disconnects, so there is no session to create or delete here.
"""

import os
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

CONNECT_URL = "wss://connect.serpbit.com/"


async def connect() -> str:
    url = urlsplit(os.environ.get("SERPBIT_CONNECT_URL", CONNECT_URL))
    query = dict(parse_qsl(url.query))
    query.setdefault("country", os.environ.get("SERPBIT_COUNTRY", "us"))
    query["key"] = os.environ["SERPBIT_API_KEY"]
    return urlunsplit(url._replace(query=urlencode(query)))


async def disconnect() -> None:
    return None
