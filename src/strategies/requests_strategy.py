import requests
from .base import ScrapingStrategy


class RequestsStrategy(ScrapingStrategy):
    """Fetches static HTML pages using the requests library."""

    _DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; NewsScraper/1.0)"
        )
    }

    def __init__(self, timeout: int = 10):
        self._timeout = timeout

    def execute(self, url: str) -> str:
        response = requests.get(url, headers=self._DEFAULT_HEADERS, timeout=self._timeout)
        response.raise_for_status()
        return response.text
