from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Article:
    id: str
    title: str
    url: str
    source: str
    author: Optional[str] = None
    score: int = 0
    published_at: Optional[datetime] = None

    def __str__(self) -> str:
        return f"Article(id={self.id}, title='{self.title}', source='{self.source}')"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "url": self.url,
            "source": self.source,
            "author": self.author,
            "score": self.score,
            "publishedAt": self.published_at.isoformat() if self.published_at else None,
        }
