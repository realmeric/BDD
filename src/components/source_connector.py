from abc import ABC, abstractmethod
from typing import List
from ..models.article import Article


class SourceConnector(ABC):
    """Abstract connector for an external news platform."""

    def __init__(self, platform: str):
        self._platform = platform
        self._fetched_articles: List[Article] = []

    @property
    def platform(self) -> str:
        return self._platform

    @property
    def fetched_articles(self) -> List[Article]:
        return list(self._fetched_articles)

    @abstractmethod
    def fetch(self) -> List[Article]:
        """Pull latest articles from the platform and return them."""
        pass

    def get_feed_data(self) -> List[Article]:
        self._fetched_articles = self.fetch()
        return self._fetched_articles


class PlatformAConnector(SourceConnector):
    """Connector for Platform A (e.g. HackerNews)."""

    def __init__(self):
        super().__init__("PlatformA")

    def fetch(self) -> List[Article]:
        return []


class PlatformBConnector(SourceConnector):
    """Connector for Platform B (e.g. Reddit)."""

    def __init__(self):
        super().__init__("PlatformB")

    def fetch(self) -> List[Article]:
        return []


class PlatformCConnector(SourceConnector):
    """Connector for Platform C (e.g. RSS feeds)."""

    def __init__(self):
        super().__init__("PlatformC")

    def fetch(self) -> List[Article]:
        return []
