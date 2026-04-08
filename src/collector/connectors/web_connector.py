"""Web connector — fetch public pricing pages, statistics, and reports via HTTP."""

from __future__ import annotations

from typing import Any

import httpx


async def fetch_page(url: str, *, timeout: float = 30.0) -> dict[str, Any]:
    """Fetch a URL and return status + text content.

    This is a low-level building block; callers should parse and normalize the response.
    """
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return {
            "url": str(resp.url),
            "status_code": resp.status_code,
            "content_type": resp.headers.get("content-type", ""),
            "text": resp.text[:500_000],  # cap to avoid memory issues
        }
