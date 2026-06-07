from abc import ABC, abstractmethod
from ..models.article import Article


class ArticleAdapter(ABC):
    """Abstract base that converts raw scraped data into a standard Article."""

    @abstractmethod
    def adapt(self, raw_data: dict) -> Article:
        """Transform source-specific raw_data into an Article instance."""
        pass
