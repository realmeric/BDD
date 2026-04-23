from datetime import datetime
from .base import ArticleAdapter
from ..models.article import Article


class RedditAdapter(ArticleAdapter):
    """Adapts Reddit JSON post data into Article objects."""

    SOURCE_NAME = "reddit"

    def adapt(self, raw_data: dict) -> Article:
        data = raw_data.get("data", raw_data)

        return Article(
            id=f"reddit_{data.get('id', '')}",
            title=data.get("title", ""),
            url=data.get("url", ""),
            source=self.SOURCE_NAME,
            author=data.get("author", ""),
            score=data.get("score", 0),
            published_at=self._from_timestamp(data.get("created_utc")),
        )

    def _from_timestamp(self, ts) -> datetime:
        if ts is None:
            return datetime.utcnow()
        return datetime.utcfromtimestamp(float(ts))
