from .managers.scraper_manager import ScraperManager
from .scrapers.base_scraper import BaseScraper
from .strategies.requests_strategy import RequestsStrategy
from .adapters.bbc_adapter import BBCAdapter
from .adapters.reddit_adapter import RedditAdapter
from .decorators.content_decorator import ContentDecorator


def build_scrapers() -> None:
    manager = ScraperManager.get_instance()

    bbc_scraper = BaseScraper(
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
    build_scrapers()
    manager = ScraperManager.get_instance()
    articles = manager.run_all()
    print(f"\nFetched {len(articles)} articles total.")
    for article in articles:
        print(f"  - [{article.source}] {article.title}")


if __name__ == "__main__":
    main()
