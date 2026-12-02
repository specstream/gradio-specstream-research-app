"""A small SpecStream client on the Python standard library, shared by the app and its tests."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request

GET_KEY = "Add your SpecStream API key in the key field. Create one under Agents & API at https://specstream.ai/workspace ($2 of free credit, no card)."


class SpecStreamError(Exception):
    pass


def base() -> str:
    return os.environ.get("SPECSTREAM_API_BASE", "https://api.specstream.ai").rstrip("/")


def call(method: str, path: str, params: dict | None = None, body: dict | None = None, key: str = "") -> dict:
    url = base() + path + ("?" + urllib.parse.urlencode(params) if params else "")
    headers = {"User-Agent": "gradio-specstream-research-app/1.0", "Accept": "application/json"}
    data = None
    if key:
        headers["Authorization"] = f"Bearer {key}"
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers, method=method), timeout=90) as answer:
            return json.loads(answer.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        text = error.read().decode("utf-8", "replace")
        if error.code in (401, 402) and not key:
            raise SpecStreamError(GET_KEY) from None
        if error.code == 429:
            raise SpecStreamError("Too many calls from here for now. Try again within the hour.") from None
        try:
            detail = json.loads(text)
            message = detail.get("error")
            message = (message or {}).get("message") if isinstance(message, dict) else message
            message = message or detail.get("detail") or text[:300]
        except ValueError:
            message = text[:300]
        raise SpecStreamError(f"SpecStream answered HTTP {error.code}: {message}") from None
    except urllib.error.URLError as error:
        raise SpecStreamError(f"Could not reach SpecStream: {error.reason}") from None


def text(value) -> str:
    return "" if value is None else str(value)


def find_lists(words: str, limit: int = 25) -> list[dict]:
    return call("GET", "/v1/data/lists/search", {"q": words, "limit": limit}).get("lists") or []


def sample(page: str) -> tuple[dict, list[dict[str, str]]]:
    reply = call("GET", "/v1/data/lists/sample", {"page": page})
    columns = reply.get("columns") or []
    rows = [{c: text(row.get(c)) for c in columns} for row in reply.get("rows") or []]
    return {k: reply.get(k) for k in ("title", "total_rows", "price_cents", "columns")}, rows


def search(query: str, key: str, num: int = 10, fast: bool = True) -> dict:
    if not key:
        raise SpecStreamError(GET_KEY)
    params = {"q": query, "num": num}
    if fast:
        params["speed"] = "fast"
    return call("GET", "/v1/web-search", params, key=key).get("data") or {}


def extract(urls: list[str], key: str) -> list[dict]:
    if not key:
        raise SpecStreamError(GET_KEY)
    data = call("POST", "/v1/extract", body={"urls": urls[:20], "format": "markdown"}, key=key).get("data") or {}
    return data.get("results") or []
