from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class NewsItem:
    id: int
    title: str
    content: str
    source: str
    timestamp: Optional[datetime] = None

    def __str__(self) -> str:
        return f"NewsItem(id={self.id}, title='{self.title}', source='{self.source}')"
