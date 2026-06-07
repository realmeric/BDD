from flask import Flask, jsonify, Response, request, abort
from ..components.news_aggregator import NewsAggregator
from ..components.source_connector import PlatformAConnector, PlatformBConnector, PlatformCConnector
from ..database.repository import DatabaseRepository


class WebServer:
    """HTTP presentation layer — wraps Flask and exposes news & user endpoints.

    Sequence (mirrors communication diagram):
      Client → WebServer → NewsAggregator → (cache check) → SourceConnectors
                        → DatabaseRepository (for user/bookmark/history queries)
    """

    def __init__(self, host: str = "0.0.0.0", port: int = 5000, db_url: str = "sqlite:///news.db"):
        self._host = host
        self._port = port
        self._app = Flask(__name__)
        self._aggregator = self._build_aggregator(db_url)
        self._repo = DatabaseRepository(db_url=db_url)
        self._register_routes()

    def _build_aggregator(self, db_url: str) -> NewsAggregator:
        aggregator = NewsAggregator(db_url=db_url)
        aggregator.add_source(PlatformAConnector())
        aggregator.add_source(PlatformBConnector())
        aggregator.add_source(PlatformCConnector())
        return aggregator

    def _register_routes(self) -> None:
        app = self._app
        app.add_url_rule("/latest", "latest", self._handle_latest)
        app.add_url_rule("/articles", "articles", self._handle_articles)
        app.add_url_rule("/articles/search", "search", self._handle_search)
        app.add_url_rule("/articles/<int:article_id>", "article_detail", self._handle_article_detail)
        app.add_url_rule("/sources", "sources", self._handle_sources)
        app.add_url_rule("/users", "users", self._handle_users)
        app.add_url_rule("/users/<int:user_id>/bookmarks", "bookmarks", self._handle_bookmarks)
        app.add_url_rule("/users/<int:user_id>/history", "history", self._handle_history)
        app.add_url_rule("/users/<int:user_id>/subscriptions", "subscriptions", self._handle_subscriptions)
        app.add_url_rule("/popular", "popular", self._handle_popular)

    # ------------------------------------------------------------------
    # Route handlers
    # ------------------------------------------------------------------

    def _handle_latest(self) -> Response:
        articles = self._aggregator.fetch_aggregated_news()
        payload = [a.to_dict() for a in articles]
        return jsonify({"articles": payload, "count": len(payload)})

    def _handle_articles(self) -> Response:
        source_id = request.args.get("source_id", type=int)
        limit = request.args.get("limit", default=50, type=int)
        rows = self._repo.get_articles(source_id=source_id, limit=limit)
        return jsonify({
            "articles": [self._article_to_dict(a) for a in rows],
            "count": len(rows),
        })

    def _handle_search(self) -> Response:
        keyword = request.args.get("q", "").strip()
        if not keyword:
            return jsonify({"error": "query param 'q' required"}), 400
        rows = self._repo.search_articles(keyword)
        return jsonify({
            "query": keyword,
            "articles": [self._article_to_dict(a) for a in rows],
            "count": len(rows),
        })

    def _handle_article_detail(self, article_id: int) -> Response:
        rows = self._repo.get_articles(limit=1000)
        match = next((a for a in rows if a.article_id == article_id), None)
        if not match:
            abort(404)
        return jsonify(self._article_to_dict(match))

    def _handle_sources(self) -> Response:
        sources = self._repo.get_active_sources()
        return jsonify({
            "sources": [
                {
                    "id": s.source_id,
                    "name": s.name,
                    "feed_url": s.feed_url,
                    "language": s.language,
                    "last_fetched_at": s.last_fetched_at.isoformat() if s.last_fetched_at else None,
                }
                for s in sources
            ]
        })

    def _handle_users(self) -> Response:
        users = self._repo.get_all_users()
        return jsonify({
            "users": [
                {"id": u.user_id, "username": u.username, "email": u.email}
                for u in users
            ]
        })

    def _handle_bookmarks(self, user_id: int) -> Response:
        articles = self._repo.get_user_bookmarks(user_id)
        return jsonify({
            "user_id": user_id,
            "bookmarks": [self._article_to_dict(a) for a in articles],
            "count": len(articles),
        })

    def _handle_history(self, user_id: int) -> Response:
        articles = self._repo.get_read_history(user_id)
        return jsonify({
            "user_id": user_id,
            "history": [self._article_to_dict(a) for a in articles],
            "count": len(articles),
        })

    def _handle_subscriptions(self, user_id: int) -> Response:
        sources = self._repo.get_user_subscriptions(user_id)
        return jsonify({
            "user_id": user_id,
            "subscriptions": [
                {"id": s.source_id, "name": s.name, "feed_url": s.feed_url}
                for s in sources
            ],
        })

    def _handle_popular(self) -> Response:
        limit = request.args.get("limit", default=10, type=int)
        popular = self._repo.get_most_read_articles(limit=limit)
        return jsonify({
            "popular": [
                {**self._article_to_dict(a), "read_count": count}
                for a, count in popular
            ]
        })

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _article_to_dict(a) -> dict:
        return {
            "id": a.article_id,
            "guid": a.guid,
            "title": a.title,
            "url": a.article_url,
            "author": a.author,
            "published_at": a.published_at.isoformat() if a.published_at else None,
            "fetched_at": a.fetched_at.isoformat() if a.fetched_at else None,
            "source_id": a.source_id,
        }

    def run(self) -> None:
        self._app.run(host=self._host, port=self._port, debug=False)
