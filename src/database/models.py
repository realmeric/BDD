from datetime import datetime
from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey,
    Integer, String, Text, create_engine,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Category(Base):
    __tablename__ = "categories"

    category_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    rss_sources = relationship("RssSource", back_populates="category")


class RssSource(Base):
    __tablename__ = "rss_sources"

    source_id = Column(Integer, primary_key=True, autoincrement=True)
    category_id = Column(Integer, ForeignKey("categories.category_id"))
    name = Column(String, nullable=False)
    feed_url = Column(String, nullable=False)
    website_url = Column(String)
    language = Column(String(10))
    last_fetched_at = Column(DateTime)
    is_active = Column(Boolean, default=True)

    category = relationship("Category", back_populates="rss_sources")
    articles = relationship("Article", back_populates="source")
    subscriptions = relationship("UserSubscription", back_populates="source")


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    subscriptions = relationship("UserSubscription", back_populates="user")
    bookmarks = relationship("UserBookmark", back_populates="user")
    read_history = relationship("ReadHistory", back_populates="user")


class Article(Base):
    __tablename__ = "articles"

    article_id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey("rss_sources.source_id"))
    guid = Column(String, unique=True)
    title = Column(String, nullable=False)
    summary = Column(Text)
    content = Column(Text)
    author = Column(String)
    article_url = Column(String)
    image_url = Column(String)
    published_at = Column(DateTime)
    fetched_at = Column(DateTime, default=datetime.utcnow)

    source = relationship("RssSource", back_populates="articles")
    tags = relationship("Tag", secondary="article_tags", back_populates="articles")
    bookmarks = relationship("UserBookmark", back_populates="article")
    read_history = relationship("ReadHistory", back_populates="article")


class Tag(Base):
    __tablename__ = "tags"

    tag_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
    slug = Column(String, unique=True, nullable=False)

    articles = relationship("Article", secondary="article_tags", back_populates="tags")


class ArticleTag(Base):
    __tablename__ = "article_tags"

    article_id = Column(Integer, ForeignKey("articles.article_id"), primary_key=True)
    tag_id = Column(Integer, ForeignKey("tags.tag_id"), primary_key=True)


class UserSubscription(Base):
    __tablename__ = "user_subscriptions"

    subscription_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    source_id = Column(Integer, ForeignKey("rss_sources.source_id"), nullable=False)
    subscribed_at = Column(DateTime, default=datetime.utcnow)
    notify_enabled = Column(Boolean, default=True)

    user = relationship("User", back_populates="subscriptions")
    source = relationship("RssSource", back_populates="subscriptions")


class UserBookmark(Base):
    __tablename__ = "user_bookmarks"

    bookmark_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.article_id"), nullable=False)
    bookmarked_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="bookmarks")
    article = relationship("Article", back_populates="bookmarks")


class ReadHistory(Base):
    __tablename__ = "read_history"

    history_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    article_id = Column(Integer, ForeignKey("articles.article_id"), nullable=False)
    read_at = Column(DateTime, default=datetime.utcnow)
    read_duration_s = Column(Integer)

    user = relationship("User", back_populates="read_history")
    article = relationship("Article", back_populates="read_history")
