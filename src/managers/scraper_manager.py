from typing import List, Optional
from ..scrapers.base_scraper import BaseScraper
from ..models.article import Article


class ScraperManager:
    """Singleton that owns all registered scrapers and runs them on demand."""

    _instance: Optional["ScraperManager"] = None

    def __init__(self):
        if ScraperManager._instance is not None:
            raise RuntimeError("Use ScraperManager.get_instance() instead")
        self._scrapers: List[BaseScraper] = []

    @classmethod
    def get_instance(cls) -> "ScraperManager":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def register_scraper(self, scraper: BaseScraper) -> None:
        self._scrapers.append(scraper)

    def run_all(self) -> List[Article]:
        results: List[Article] = []
        for scraper in self._scrapers:
            try:
                articles = scraper.template_method()
                results.extend(articles)
            except Exception as exc:
                print(f"[ScraperManager] Scraper failed: {exc}")
        return results
