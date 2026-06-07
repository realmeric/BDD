import hashlib
from datetime import datetime
from bs4 import BeautifulSoup
from .base import ArticleAdapter
from ..models.article import Article


class CNNAdapter(ArticleAdapter):
    """Adapts CNN HTML page content into Article objects."""

    SOURCE_NAME = "cnn"

    def adapt(self, raw_data: dict) -> Article:
        html = raw_data.get("html", "")
        url = raw_data.get("url", "")
        soup = BeautifulSoup(html, "html.parser")

        title = self._extract_title(soup)
        author = self._extract_author(soup)
        published_at = self._extract_date(soup)

        return Article(
            id=self._generate_id(url),
            title=title,
            url=url,
            source=self.SOURCE_NAME,
            author=author,
            score=0,
            published_at=published_at,
        )

    def _extract_title(self, soup: BeautifulSoup) -> str:
        tag = soup.find("h1") or soup.find("meta", property="og:title")
        if tag:
            return tag.get("content", "") or tag.get_text(strip=True)
        return ""

    def _extract_author(self, soup: BeautifulSoup) -> str:
        tag = soup.find("meta", attrs={"name": "author"})
        return tag.get("content", "CNN") if tag else "CNN"

    def _extract_date(self, soup: BeautifulSoup) -> datetime:
        tag = soup.find("meta", property="article:published_time")
        if tag:
            try:
                return datetime.fromisoformat(tag.get("content", ""))
            except (ValueError, TypeError):
                pass
        return datetime.utcnow()

    def _generate_id(self, url: str) -> str:
        return hashlib.md5(url.encode()).hexdigest()
