from datetime import datetime
from typing import List, Optional
from .source_connector import SourceConnector
from .cache_manager import CacheManager
from ..models.article import Article

_CACHE_KEY = "latest_headlines"
_CACHE_TTL = 300


class NewsAggregator:
    """Orchestrates multiple SourceConnectors with cache-hit/miss logic.

    Flow (mirrors communication diagram):
      1. Check CacheManager for cached data.
      2. On hit  → return cached articles immediately.
      3. On miss → collect from all connectors, store in DB, update cache.
    """

    def __init__(self, sources: Optional[List[SourceConnector]] = None):
        self.last_update: Optional[datetime] = None
        self.sources: List[SourceConnector] = sources or []
        self._cache = CacheManager()

    def add_source(self, connector: SourceConnector) -> None:
        self.sources.append(connector)

    def fetch_aggregated_news(self) -> List[Article]:
        cached = self._cache.get(_CACHE_KEY)
        if cached is not None:
            print("[NewsAggregator] Cache hit — returning cached articles")
            return cached

        print("[NewsAggregator] Cache miss — collecting from platforms")
        articles = self._collect_from_platforms()
        self._store_normalized_articles(articles)
        self._cache.set(_CACHE_KEY, articles, ttl=_CACHE_TTL)
        self.last_update = datetime.utcnow()
        return articles

    def _collect_from_platforms(self) -> List[Article]:
        results: List[Article] = []
        for connector in self.sources:
            try:
                feed = connector.get_feed_data()
                results.extend(feed)
            except Exception as exc:
                print(f"[NewsAggregator] {connector.platform} failed: {exc}")
        return results

    def _store_normalized_articles(self, articles: List[Article]) -> None:
        print(f"[NewsAggregator] Storing {len(articles)} articles to database")
