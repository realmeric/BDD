from abc import ABC, abstractmethod


class ScrapingStrategy(ABC):
    """Interface for all scraping strategies."""

    @abstractmethod
    def execute(self, url: str) -> str:
        """Fetch raw content from the given URL and return it as a string."""
        pass
