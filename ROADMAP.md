# BBD Roadmap

## Done
- [x] Fetch top 10 stories from HackerNews
- [x] Normalize data to a common Article format
- [x] Persist articles to SQLite
- [x] GET /articles — JSON API
- [x] GET /rss — RSS feed
- [x] GET / — basic HTML reader
- [x] Add Reddit source (sources/reddit.js)
- [ ] did fetcher.js to automatically fetch and save from multiple sources

## Up Next
- [ ] GET / — styled HTML reader (readable, not raw)
- [ ] Add generic RSS source — ingest any RSS feed URL (sources/rss.js)
- [ ] Auto-refresh — cron job that re-fetches all sources every N minutes
- [ ] GET /articles?source=hackernews — filter by source

## Later
- [ ] Add scraping source (cheerio or puppeteer)
- [ ] Pagination on /articles and /
- [ ] Multiple RSS feeds (per source, per tag)
- [ ] Simple frontend with search/filter
- [ ] Config file for sources (add/remove without touching code)
