# BDD — News Aggregator

A unified news aggregation platform that fetches top stories from HackerNews, Reddit, BBC News, and RSS feeds, then serves them through a web UI, JSON API, and RSS feed.

---

## Requirements

- **Node.js** >= 18.x
- **npm** >= 9.x
- **Python** >= 3.10
- **pip**

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/realmeric/BDD.git
cd BDD
```

### 2. Install Node.js dependencies

```bash
npm install
```

### 3. Install Python dependencies

```bash
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

---

## Running the Project

### Node.js Server (main server)

```bash
npm start
```

Runs at **http://localhost:3000**

On startup the server will:
- Initialize the SQLite database (`bdd.db`)
- Fetch articles from all sources immediately
- Schedule a background refresh every day at 08:00 UTC

### Python Scraper

```bash
python src/main.py
```

Runs the scraper pipeline (BBC, Reddit via SQLAlchemy ORM) and saves results to the database.

### Python Flask API (optional)

```bash
python -c "from src.web.web_server import app; app.run(port=5000)"
```

Runs at **http://localhost:5000**

---

## Endpoints

### Node.js (port 3000)

| Route | Description |
|-------|-------------|
| `GET /` | HTML view of all articles |
| `GET /articles` | JSON list of articles |
| `GET /articles?source=hackernews` | Filter by source |
| `GET /rss` | RSS feed output |

**Available source values:** `hackernews`, `reddit`, `bbc`

### Python Flask (port 5000)

| Route | Description |
|-------|-------------|
| `GET /latest` | JSON list of aggregated articles |

---

## Quick Test

```bash
# All articles
curl http://localhost:3000/articles

# Filter by source
curl "http://localhost:3000/articles?source=reddit"

# RSS feed
curl http://localhost:3000/rss

# Python endpoint
curl http://localhost:5000/latest
```

---

## Project Structure

```
BDD/
├── server.js          Express server, routes, cron job
├── fetcher.js         Fetches from all sources
├── normalizer.js      Normalizes raw responses into Article format
├── storage.js         SQLite read/write
├── sources/           Per-source fetchers (hackernews, reddit, rss)
├── views/             EJS HTML templates
├── requirements.txt   Python dependencies
├── package.json       Node.js dependencies
└── src/               Python implementation
    ├── main.py        Entry point
    ├── web/           Flask server
    ├── scrapers/      Template Method scraper pipeline
    ├── strategies/    HTTP vs Selenium fetch strategies
    ├── adapters/      Per-source normalizers (BBC, Reddit, CNN)
    ├── decorators/    Content post-processing
    ├── managers/      Singleton scraper registry
    ├── components/    NewsAggregator + CacheManager
    ├── database/      SQLAlchemy models and repository
    └── models/        Domain objects (Article, User, Subscription)
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Cannot find module 'express'` | Run `npm install` |
| `ModuleNotFoundError` | Activate venv and run `pip install -r requirements.txt` |
| Port already in use | `lsof -ti:3000 \| xargs kill` |
| Selenium errors | Install ChromeDriver matching your Chrome version |
