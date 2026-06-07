import re
from ..adapters.base import ArticleAdapter
from ..models.article import Article


class ContentDecorator(ArticleAdapter):
    """Wraps any ArticleAdapter and cleans the article title/content after adaptation."""

    def __init__(self, wrapped: ArticleAdapter):
        self._wrapped = wrapped

    def adapt(self, raw_data: dict) -> Article:
        article = self._wrapped.adapt(raw_data)
        article.title = self.clean(article.title)
        return article

    def clean(self, text: str) -> str:
        """Strip HTML tags and normalize whitespace."""
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"&[a-z]+;", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()
