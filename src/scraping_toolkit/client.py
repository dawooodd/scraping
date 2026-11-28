"""Ethical HTTP client with rate limiting, exponential backoff, and robots.txt checks."""

from __future__ import annotations

import time
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests


class PoliteHttpClient:
    """Rate-limited HTTP client that respects robots.txt and retries transient failures."""

    RETRYABLE_STATUS = {429, 500, 502, 503, 504}

    def __init__(
        self,
        user_agent: str = "PoliteScraperToolkit/1.0 (+https://github.com/dawooodd/scraping)",
        min_delay_seconds: float = 1.0,
        max_retries: int = 3,
        timeout_seconds: float = 15.0,
        respect_robots: bool = True,
    ) -> None:
        self.user_agent = user_agent
        self.min_delay_seconds = min_delay_seconds
        self.max_retries = max_retries
        self.timeout_seconds = timeout_seconds
        self.respect_robots = respect_robots
        self._last_request_by_host: dict[str, float] = {}
        self._robots_cache: dict[str, RobotFileParser] = {}
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})

    def is_allowed(self, url: str) -> bool:
        """Check whether fetching `url` is permitted by the host's robots.txt."""
        if not self.respect_robots:
            return True
        parsed = urlparse(url)
        base = f"{parsed.scheme}://{parsed.netloc}"
        rp = self._robots_cache.get(base)
        if rp is None:
            rp = RobotFileParser()
            rp.set_url(f"{base}/robots.txt")
            try:
                rp.read()
            except Exception:
                return True
            self._robots_cache[base] = rp
        return rp.can_fetch(self.user_agent, url)

    def _throttle(self, host: str) -> None:
        last = self._last_request_by_host.get(host)
        if last is not None:
            elapsed = time.monotonic() - last
            if elapsed < self.min_delay_seconds:
                time.sleep(self.min_delay_seconds - elapsed)
        self._last_request_by_host[host] = time.monotonic()

    def get_text(self, url: str) -> str:
        """Fetch URL HTML text with robots.txt validation, throttling, and retry backoff."""
        if not self.is_allowed(url):
            raise PermissionError(f"Blocked by robots.txt: {url}")

        host = urlparse(url).netloc
        last_exc: Exception | None = None
        for attempt in range(self.max_retries):
            self._throttle(host)
            try:
                resp = self.session.get(url, timeout=self.timeout_seconds)
                if resp.status_code in self.RETRYABLE_STATUS and attempt < self.max_retries - 1:
                    time.sleep(2**attempt)
                    continue
                resp.raise_for_status()
                return resp.text
            except requests.RequestException as exc:
                last_exc = exc
                if attempt < self.max_retries - 1:
                    time.sleep(2**attempt)
        raise RuntimeError(f"Failed to fetch {url} after {self.max_retries} attempts") from last_exc
