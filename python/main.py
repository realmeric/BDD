from .managers.scraper_manager import ScraperManager
from .scrapers.base_scraper import BaseScraper
from .scrapers.rss_scraper import RssScraper
from .strategies.requests_strategy import RequestsStrategy
from .adapters.bbc_adapter import BBCAdapter
from .adapters.reddit_adapter import RedditAdapter
from .decorators.content_decorator import ContentDecorator
from .database.repository import DatabaseRepository
from .database.models import RssSource, Category


def _seed_sources(repo: DatabaseRepository) -> dict[str, int]:
    """Ensure baseline categories and RSS sources exist; return name→id map."""
    tech = repo.add_category("Technology", "technology", "Tech and programming news")
    world = repo.add_category("World", "world", "World news and current events")

    bbc = repo.add_source(
        RssSource(
            name="bbc",
            feed_url="https://feeds.bbci.co.uk/news/rss.xml",
            website_url="https://bbc.co.uk",
            language="en",
            category_id=world.category_id,
            is_active=True,
        )
    )
    reddit = repo.add_source(
        RssSource(
            name="reddit",
            feed_url="https://www.reddit.com/r/programming/top.json?limit=10&t=day",
            website_url="https://reddit.com/r/programming",
            language="en",
            category_id=tech.category_id,
            is_active=True,
        )
    )
    return {"bbc": bbc.source_id, "reddit": reddit.source_id}


def build_scrapers() -> None:
    manager = ScraperManager.get_instance()

    bbc_scraper = RssScraper(
        url="https://feeds.bbci.co.uk/news/rss.xml",
        strategy=RequestsStrategy(),
        adapter=ContentDecorator(BBCAdapter()),
    )

    reddit_scraper = BaseScraper(
        url="https://www.reddit.com/r/programming/top.json?limit=10&t=day",
        strategy=RequestsStrategy(),
        adapter=ContentDecorator(RedditAdapter()),
    )

    manager.register_scraper(bbc_scraper)
    manager.register_scraper(reddit_scraper)


def main() -> None:
    repo = DatabaseRepository()

    # --- Seed categories & sources ---
    print("\n=== Seeding database ===")
    source_ids = _seed_sources(repo)
    print(f"  Sources ready: {list(source_ids.keys())}")

    # --- Seed demo users ---
    alice = repo.add_user("alice", "alice@example.com", "hashed_pw_alice")
    bob = repo.add_user("bob", "bob@example.com", "hashed_pw_bob")
    print(f"  Users ready: alice (id={alice.user_id}), bob (id={bob.user_id})")

    # --- Scrape and persist articles ---
    print("\n=== Fetching articles ===")
    build_scrapers()
    manager = ScraperManager.get_instance()
    articles = manager.run_all()
    print(f"Fetched {len(articles)} articles total.")

    for source_name, source_id in source_ids.items():
        source_articles = [a for a in articles if a.source == source_name]
        saved = repo.save_articles_from_feed(source_articles, source_id)
        repo.mark_source_fetched(source_id)
        print(f"  [{source_name}] saved {saved} new articles to DB")

    # --- SQL queries ---
    print("\n=== SQL queries ===")

    total = repo.get_article_count()
    print(f"  Total articles in DB: {total}")

    latest = repo.get_articles(limit=5)
    print(f"  Latest 5 articles:")
    for a in latest:
        print(f"    [{a.article_id}] {a.title[:60]}")

    bbc_articles = repo.get_articles_by_source_name("bbc")
    print(f"  BBC articles: {len(bbc_articles)}")

    # --- Subscribe users to sources ---
    print("\n=== Subscriptions ===")
    bbc_id = source_ids["bbc"]
    reddit_id = source_ids["reddit"]

    repo.subscribe_user(alice.user_id, bbc_id)
    repo.subscribe_user(alice.user_id, reddit_id)
    repo.subscribe_user(bob.user_id, bbc_id)

    alice_subs = repo.get_user_subscriptions(alice.user_id)
    print(f"  Alice subscribed to: {[s.name for s in alice_subs]}")

    # --- Bookmark articles ---
    print("\n=== Bookmarks ===")
    db_articles = repo.get_articles(limit=3)
    if db_articles:
        repo.bookmark_article(alice.user_id, db_articles[0].article_id)
        if len(db_articles) > 1:
            repo.bookmark_article(alice.user_id, db_articles[1].article_id)
        repo.bookmark_article(bob.user_id, db_articles[0].article_id)

    alice_bm = repo.get_user_bookmarks(alice.user_id)
    print(f"  Alice bookmarks: {len(alice_bm)} article(s)")

    # --- Read history ---
    print("\n=== Read History ===")
    if db_articles:
        repo.record_read(alice.user_id, db_articles[0].article_id, duration_s=45)
        repo.record_read(bob.user_id, db_articles[0].article_id, duration_s=120)
        if len(db_articles) > 1:
            repo.record_read(alice.user_id, db_articles[1].article_id, duration_s=30)

    alice_history = repo.get_read_history(alice.user_id)
    print(f"  Alice read history: {len(alice_history)} article(s)")

    # --- Tags ---
    print("\n=== Tags ===")
    tag_tech = repo.add_tag("Technology", "technology")
    tag_ai = repo.add_tag("AI", "ai")
    if db_articles:
        repo.tag_article(db_articles[0].article_id, tag_tech.tag_id)
        repo.tag_article(db_articles[0].article_id, tag_ai.tag_id)

    tagged = repo.get_articles_by_tag("technology")
    print(f"  Articles tagged 'technology': {len(tagged)}")

    # --- Most-read ---
    print("\n=== Most-read articles ===")
    popular = repo.get_most_read_articles(limit=5)
    for article, count in popular:
        print(f"  [{count} reads] {article.title[:60]}")

    print("\n=== Done ===")


if __name__ == "__main__":
    main()
