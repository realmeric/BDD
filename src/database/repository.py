from typing import List, Optional
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from .models import Base, Article as ArticleORM, RssSource, User


class DatabaseRepository:
    """Data access layer — wraps SQLAlchemy session operations."""

    def __init__(self, db_url: str = "sqlite:///news.db"):
        self._engine = create_engine(db_url)
        Base.metadata.create_all(self._engine)

    def save_article(self, article: ArticleORM) -> None:
        with Session(self._engine) as session:
            existing = session.get(ArticleORM, article.article_id)
            if not existing:
                session.add(article)
                session.commit()

    def get_articles(self, source_id: Optional[int] = None) -> List[ArticleORM]:
        with Session(self._engine) as session:
            query = session.query(ArticleORM)
            if source_id is not None:
                query = query.filter(ArticleORM.source_id == source_id)
            return query.order_by(ArticleORM.published_at.desc()).all()

    def get_user_by_username(self, username: str) -> Optional[User]:
        with Session(self._engine) as session:
            return session.query(User).filter_by(username=username).first()

    def add_source(self, source: RssSource) -> None:
        with Session(self._engine) as session:
            session.add(source)
            session.commit()
