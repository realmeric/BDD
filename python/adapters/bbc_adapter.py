import hashlib
from datetime import datetime
from .base import ArticleAdapter
from ..models.article import Article


class BBCAdapter(ArticleAdapter):
    """Adapts BBC RSS feed entries into Article objects."""

    SOURCE_NAME = "bbc"

    def adapt(self, raw_data: dict) -> Article:
        title = raw_data.get("title", "")
        url = raw_data.get("link", "")
        published = self._parse_date(raw_data.get("published", ""))

        return Article(
            id=self._generate_id(url),
            title=title,
            url=url,
            source=self.SOURCE_NAME,
            author=raw_data.get("author", "BBC News"),
            score=0,
            published_at=published,
        )

    def _generate_id(self, url: str) -> str:
        return hashlib.md5(url.encode()).hexdigest()

    def _parse_date(self, date_str: str) -> datetime:
        formats = ["%a, %d %b %Y %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S%z"]
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except (ValueError, TypeError):
                continue
        return datetime.utcnow()
