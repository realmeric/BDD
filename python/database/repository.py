from datetime import datetime
from typing import List, Optional

from sqlalchemy import create_engine, func
from sqlalchemy.orm import Session

from .models import (
    Base,
    Article as ArticleORM,
    Category,
    RssSource,
    Tag,
    ArticleTag,
    User,
    UserSubscription,
    UserBookmark,
    ReadHistory,
)
from ..models.article import Article as ArticleDTO


class DatabaseRepository:
    """Data access layer — wraps SQLAlchemy session operations."""

    def __init__(self, db_url: str = "sqlite:///news.db"):
        self._engine = create_engine(db_url, echo=False)
        Base.metadata.create_all(self._engine)

    # ------------------------------------------------------------------
    # Categories
    # ------------------------------------------------------------------

    def add_category(self, name: str, slug: str, description: str = "") -> Category:
        with Session(self._engine) as session:
            existing = session.query(Category).filter_by(slug=slug).first()
            if existing:
                return existing
            cat = Category(name=name, slug=slug, description=description)
            session.add(cat)
            session.commit()
            session.refresh(cat)
            return cat

    def get_categories(self) -> List[Category]:
        with Session(self._engine) as session:
            return session.query(Category).order_by(Category.name).all()

    # ------------------------------------------------------------------
    # RSS Sources
    # ------------------------------------------------------------------

    def add_source(self, source: RssSource) -> RssSource:
        with Session(self._engine) as session:
            existing = session.query(RssSource).filter_by(feed_url=source.feed_url).first()
            if existing:
                return existing
            session.add(source)
            session.commit()
            session.refresh(source)
            return source

    def get_active_sources(self) -> List[RssSource]:
        with Session(self._engine) as session:
            return session.query(RssSource).filter_by(is_active=True).all()

    def mark_source_fetched(self, source_id: int) -> None:
        with Session(self._engine) as session:
            source = session.get(RssSource, source_id)
            if source:
                source.last_fetched_at = datetime.utcnow()
                session.commit()

    # ------------------------------------------------------------------
    # Articles
    # ------------------------------------------------------------------

    def upsert_article_from_dto(self, dto: ArticleDTO, source_id: int) -> ArticleORM:
        """Convert a fetched Article dataclass into an ORM row and persist it."""
        with Session(self._engine) as session:
            existing = session.query(ArticleORM).filter_by(guid=dto.id).first()
            if existing:
                return existing
            orm = ArticleORM(
                source_id=source_id,
                guid=dto.id,
                title=dto.title,
                article_url=dto.url,
                author=dto.author,
                published_at=dto.published_at,
                fetched_at=datetime.utcnow(),
            )
            session.add(orm)
            session.commit()
            session.refresh(orm)
            return orm

    def save_articles_from_feed(
        self, articles: List[ArticleDTO], source_id: int
    ) -> int:
        """Bulk-upsert a list of fetched article DTOs. Returns count of new rows."""
        saved = 0
        for dto in articles:
            with Session(self._engine) as session:
                exists = session.query(ArticleORM).filter_by(guid=dto.id).first()
                if exists:
                    continue
                orm = ArticleORM(
                    source_id=source_id,
                    guid=dto.id,
                    title=dto.title,
                    article_url=dto.url,
                    author=dto.author,
                    published_at=dto.published_at,
                    fetched_at=datetime.utcnow(),
                )
                session.add(orm)
                session.commit()
                saved += 1
        return saved

    def get_articles(
        self,
        source_id: Optional[int] = None,
        limit: int = 50,
    ) -> List[ArticleORM]:
        with Session(self._engine) as session:
            q = session.query(ArticleORM)
            if source_id is not None:
                q = q.filter(ArticleORM.source_id == source_id)
            return q.order_by(ArticleORM.published_at.desc()).limit(limit).all()

    def get_article_by_guid(self, guid: str) -> Optional[ArticleORM]:
        with Session(self._engine) as session:
            return session.query(ArticleORM).filter_by(guid=guid).first()

    def get_article_count(self) -> int:
        with Session(self._engine) as session:
            return session.query(func.count(ArticleORM.article_id)).scalar()

    def get_articles_by_source_name(self, source_name: str) -> List[ArticleORM]:
        with Session(self._engine) as session:
            return (
                session.query(ArticleORM)
                .join(RssSource, ArticleORM.source_id == RssSource.source_id)
                .filter(RssSource.name == source_name)
                .order_by(ArticleORM.published_at.desc())
                .all()
            )

    def search_articles(self, keyword: str) -> List[ArticleORM]:
        with Session(self._engine) as session:
            pattern = f"%{keyword}%"
            return (
                session.query(ArticleORM)
                .filter(
                    ArticleORM.title.ilike(pattern)
                    | ArticleORM.summary.ilike(pattern)
                )
                .order_by(ArticleORM.published_at.desc())
                .all()
            )

    # ------------------------------------------------------------------
    # Tags
    # ------------------------------------------------------------------

    def add_tag(self, name: str, slug: str) -> Tag:
        with Session(self._engine) as session:
            existing = session.query(Tag).filter_by(slug=slug).first()
            if existing:
                return existing
            tag = Tag(name=name, slug=slug)
            session.add(tag)
            session.commit()
            session.refresh(tag)
            return tag

    def tag_article(self, article_id: int, tag_id: int) -> None:
        with Session(self._engine) as session:
            exists = (
                session.query(ArticleTag)
                .filter_by(article_id=article_id, tag_id=tag_id)
                .first()
            )
            if not exists:
                session.add(ArticleTag(article_id=article_id, tag_id=tag_id))
                session.commit()

    def get_articles_by_tag(self, tag_slug: str) -> List[ArticleORM]:
        with Session(self._engine) as session:
            return (
                session.query(ArticleORM)
                .join(ArticleTag, ArticleORM.article_id == ArticleTag.article_id)
                .join(Tag, ArticleTag.tag_id == Tag.tag_id)
                .filter(Tag.slug == tag_slug)
                .order_by(ArticleORM.published_at.desc())
                .all()
            )

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------

    def add_user(self, username: str, email: str, password_hash: str) -> User:
        with Session(self._engine) as session:
            existing = session.query(User).filter_by(username=username).first()
            if existing:
                return existing
            user = User(username=username, email=email, password_hash=password_hash)
            session.add(user)
            session.commit()
            session.refresh(user)
            return user

    def get_user_by_username(self, username: str) -> Optional[User]:
        with Session(self._engine) as session:
            return session.query(User).filter_by(username=username).first()

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        with Session(self._engine) as session:
            return session.get(User, user_id)

    def get_all_users(self) -> List[User]:
        with Session(self._engine) as session:
            return session.query(User).filter_by(is_active=True).all()

    def deactivate_user(self, user_id: int) -> None:
        with Session(self._engine) as session:
            user = session.get(User, user_id)
            if user:
                user.is_active = False
                session.commit()

    # ------------------------------------------------------------------
    # Subscriptions
    # ------------------------------------------------------------------

    def subscribe_user(
        self, user_id: int, source_id: int, notify: bool = True
    ) -> UserSubscription:
        with Session(self._engine) as session:
            existing = (
                session.query(UserSubscription)
                .filter_by(user_id=user_id, source_id=source_id)
                .first()
            )
            if existing:
                return existing
            sub = UserSubscription(
                user_id=user_id,
                source_id=source_id,
                notify_enabled=notify,
            )
            session.add(sub)
            session.commit()
            session.refresh(sub)
            return sub

    def get_user_subscriptions(self, user_id: int) -> List[RssSource]:
        with Session(self._engine) as session:
            return (
                session.query(RssSource)
                .join(
                    UserSubscription,
                    RssSource.source_id == UserSubscription.source_id,
                )
                .filter(UserSubscription.user_id == user_id)
                .all()
            )

    def unsubscribe_user(self, user_id: int, source_id: int) -> None:
        with Session(self._engine) as session:
            sub = (
                session.query(UserSubscription)
                .filter_by(user_id=user_id, source_id=source_id)
                .first()
            )
            if sub:
                session.delete(sub)
                session.commit()

    # ------------------------------------------------------------------
    # Bookmarks
    # ------------------------------------------------------------------

    def bookmark_article(self, user_id: int, article_id: int) -> UserBookmark:
        with Session(self._engine) as session:
            existing = (
                session.query(UserBookmark)
                .filter_by(user_id=user_id, article_id=article_id)
                .first()
            )
            if existing:
                return existing
            bm = UserBookmark(user_id=user_id, article_id=article_id)
            session.add(bm)
            session.commit()
            session.refresh(bm)
            return bm

    def get_user_bookmarks(self, user_id: int) -> List[ArticleORM]:
        with Session(self._engine) as session:
            return (
                session.query(ArticleORM)
                .join(
                    UserBookmark,
                    ArticleORM.article_id == UserBookmark.article_id,
                )
                .filter(UserBookmark.user_id == user_id)
                .order_by(UserBookmark.bookmarked_at.desc())
                .all()
            )

    def remove_bookmark(self, user_id: int, article_id: int) -> None:
        with Session(self._engine) as session:
            bm = (
                session.query(UserBookmark)
                .filter_by(user_id=user_id, article_id=article_id)
                .first()
            )
            if bm:
                session.delete(bm)
                session.commit()

    # ------------------------------------------------------------------
    # Read History
    # ------------------------------------------------------------------

    def record_read(
        self, user_id: int, article_id: int, duration_s: int = 0
    ) -> ReadHistory:
        with Session(self._engine) as session:
            entry = ReadHistory(
                user_id=user_id,
                article_id=article_id,
                read_duration_s=duration_s,
            )
            session.add(entry)
            session.commit()
            session.refresh(entry)
            return entry

    def get_read_history(self, user_id: int, limit: int = 20) -> List[ArticleORM]:
        with Session(self._engine) as session:
            return (
                session.query(ArticleORM)
                .join(
                    ReadHistory,
                    ArticleORM.article_id == ReadHistory.article_id,
                )
                .filter(ReadHistory.user_id == user_id)
                .order_by(ReadHistory.read_at.desc())
                .limit(limit)
                .all()
            )

    def get_most_read_articles(self, limit: int = 10) -> List[tuple]:
        """Return (ArticleORM, read_count) ordered by popularity."""
        with Session(self._engine) as session:
            return (
                session.query(
                    ArticleORM,
                    func.count(ReadHistory.history_id).label("read_count"),
                )
                .join(ReadHistory, ArticleORM.article_id == ReadHistory.article_id)
                .group_by(ArticleORM.article_id)
                .order_by(func.count(ReadHistory.history_id).desc())
                .limit(limit)
                .all()
            )
