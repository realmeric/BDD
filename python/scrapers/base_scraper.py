from typing import List
from ..strategies.base import ScrapingStrategy
from ..adapters.base import ArticleAdapter
from ..models.article import Article


class BaseScraper:
    """Template Method: defines the fixed scraping skeleton.

    Subclasses may override fetch_raw, parse, or save to customise behaviour
    while the overall orchestration order remains unchanged.
    """

    def __init__(self, url: str, strategy: ScrapingStrategy, adapter: ArticleAdapter):
        self._url = url
        self._strategy = strategy
        self._adapter = adapter
        self._raw: str = ""
        self._articles: List[Article] = []

    # ── Template Method ──────────────────────────────────────────────────────

    def template_method(self) -> List[Article]:
        """Run the full scrape pipeline: fetch → parse → save."""
        self._raw = self._fetch_raw()
        self._articles = self._parse(self._raw)
        self._save(self._articles)
        return self._articles

    # ── Steps (can be overridden) ─────────────────────────────────────────────

    def _fetch_raw(self) -> str:
        return self._strategy.execute(self._url)

    def _parse(self, data: str) -> List[Article]:
        return [self._adapter.adapt({"html": data, "url": self._url})]

    def _save(self, articles: List[Article]) -> None:
        for article in articles:
            print(f"[BaseScraper] Saved: {article}")
