from datetime import datetime
from typing import List, Optional

from .source_connector import SourceConnector
from .cache_manager import CacheManager
from ..models.article import Article
from ..database.repository import DatabaseRepository
from ..database.models import RssSource

_CACHE_KEY = "latest_headlines"
_CACHE_TTL = 300


class NewsAggregator:
    """Orchestrates multiple SourceConnectors with cache-hit/miss logic.

    Flow (mirrors communication diagram):
      1. Check CacheManager for cached data.
      2. On hit  → return cached articles immediately.
      3. On miss → collect from all connectors, persist to DB, update cache.
    """

    def __init__(
        self,
        sources: Optional[List[SourceConnector]] = None,
        db_url: str = "sqlite:///news.db",
    ):
        self.last_update: Optional[datetime] = None
        self.sources: List[SourceConnector] = sources or []
        self._cache = CacheManager()
        self._repo = DatabaseRepository(db_url=db_url)
        self._source_ids: dict[str, int] = {}

    def add_source(self, connector: SourceConnector, source_id: int = 0) -> None:
        self.sources.append(connector)
        self._source_ids[connector.platform] = source_id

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
        if not articles:
            return

        # Group by source name so we can look up the source_id per platform
        by_source: dict[str, List[Article]] = {}
        for a in articles:
            by_source.setdefault(a.source, []).append(a)

        total_saved = 0
        for source_name, source_articles in by_source.items():
            # Resolve source_id — use pre-registered mapping or look up by name
            source_id = self._source_ids.get(source_name, 0)
            if source_id == 0:
                # Try to find the source by name in the DB
                active = self._repo.get_active_sources()
                for s in active:
                    if s.name.lower() == source_name.lower():
                        source_id = s.source_id
                        break

            if source_id == 0:
                # Create a generic source entry so FK is satisfied
                new_source = self._repo.add_source(
                    RssSource(name=source_name, feed_url=f"dynamic://{source_name}", is_active=True)
                )
                source_id = new_source.source_id

            saved = self._repo.save_articles_from_feed(source_articles, source_id)
            total_saved += saved

        print(
            f"[NewsAggregator] Stored {total_saved} new articles "
            f"({len(articles)} fetched) to database"
        )
