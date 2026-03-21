# BBD Roadmap

## Done
- [x] Fetch top 10 stories from HackerNews
- [x] Normalize data to a common Article format
- [x] Persist articles to SQLite
- [x] GET /articles — JSON API
- [x] GET /rss — RSS feed
- [x] GET / — basic HTML reader
- [x] Add Reddit source (sources/reddit.js)
- [x] did fetcher.js to automatically fetch and save from multiple sources
- [x] GET / — styled HTML reader (readable, not raw)
- [x] Auto-refresh — cron job that re-fetches all sources every N minutes
- [x] GET /articles?source=hackernews — filter by source

## Up Next
- [ ] Add generic RSS source — ingest any RSS feed URL (sources/rss.js)

## Later
- [ ] Add scraping source (cheerio or puppeteer)
- [ ] Pagination on /articles and /
- [ ] Multiple RSS feeds (per source, per tag)
- [ ] Simple frontend with search/filter
- [ ] Config file for sources (add/remove without touching code)
