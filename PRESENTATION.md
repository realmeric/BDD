# BDD — News Aggregator Platform
### Presentation Guide

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [Design Patterns](#3-design-patterns)
4. [Data Model](#4-data-model)
5. [Features & Endpoints](#5-features--endpoints)
6. [Tech Stack](#6-tech-stack)
7. [Running the Project](#7-running-the-project)
8. [Project Structure](#8-project-structure)

---

## 1. Project Overview

**BDD** is a full-stack **news aggregation platform** that pulls top stories from multiple heterogeneous sources, normalizes them into a unified format, stores them in a database, and exposes them via a web UI, JSON API, and RSS feed.

### Sources Aggregated
| Source       | Type        | What is fetched                  |
|--------------|-------------|----------------------------------|
| HackerNews   | JSON API    | Top 10 stories                   |
| Reddit       | JSON API    | Top 10 posts from /r/programming |
| BBC News     | RSS Feed    | Latest headlines                 |
| CNN          | HTML Scrape | Latest articles (via Selenium)   |

### Problem It Solves
Instead of visiting multiple news sites separately, BDD provides a **single unified interface** where all top articles from different platforms appear together — filterable by source, consumable as JSON or RSS.

---

## 2. Architecture

The project has **two layers**, representing an evolution from a quick prototype to a well-structured implementation:

### Layer 1 — Node.js Prototype (root level)
A quick Express.js server that fetches articles, stores them in SQLite, and serves them via HTML, JSON, and RSS endpoints.

```
server.js       ← Express app, routes, cron job
fetcher.js      ← Fetches from all sources
storage.js      ← SQLite read/write
normalizer.js   ← Maps raw API responses to Article format
sources/        ← Per-source fetchers (hackernews.js, reddit.js, rss.js)
views/          ← EJS HTML templates
```

### Layer 2 — Python Refactor (src/)
A pattern-driven Python implementation that applies object-oriented design patterns for extensibility and testability.

```
src/
├── main.py                     ← Entry point
├── web/web_server.py           ← Flask web server
├── scrapers/base_scraper.py    ← Template Method: fetch → parse → save
├── strategies/                 ← Strategy: HTTP vs Selenium
├── adapters/                   ← Adapter: normalize per-source format
├── decorators/                 ← Decorator: post-process articles
├── managers/scraper_manager.py ← Singleton: global scraper registry
├── components/                 ← NewsAggregator + CacheManager
├── database/                   ← SQLAlchemy ORM models + repository
└── models/                     ← Domain objects (Article, User, etc.)
```

---

## 3. Design Patterns

The Python layer was built to demonstrate classical OOP design patterns:

| Pattern           | Where Used                              | Purpose                                           |
|-------------------|-----------------------------------------|---------------------------------------------------|
| **Template Method** | `BaseScraper`                         | Defines `fetch → parse → save` pipeline; subclasses fill in steps |
| **Strategy**      | `ScrapingStrategy` (Requests/Selenium)  | Swap HTTP client vs browser automation at runtime |
| **Adapter**       | `BBCAdapter`, `RedditAdapter`, `CNNAdapter` | Normalize platform-specific formats into one `Article` schema |
| **Decorator**     | `ContentDecorator`                      | Strip HTML, clean content post-fetch without modifying scrapers |
| **Singleton**     | `ScraperManager`                        | One global registry of all active scrapers        |
| **Repository**    | `database/repository.py`                | Abstract data access — swap DB backend without touching business logic |

---

## 4. Data Model

### Article (core domain object)

```
Article
├── id            string    Unique identifier
├── title         string    Article headline
├── url           string    Link to original article
├── author        string    Author / submitter
├── score         int       Engagement metric (upvotes, likes)
├── published_at  datetime  Publication timestamp (ISO 8601)
└── source        string    Origin platform (hackernews | reddit | rss | bbc | cnn)
```

### Database Models (SQLAlchemy ORM)

```
User           ← id, email, preferences
Subscription   ← user_id, source, created_at
NewsItem       ← mirrors Article, persisted to SQLite
```

---

## 5. Features & Endpoints

### Node.js Server (Port 3000)

| Method | Route        | Description                                           |
|--------|--------------|-------------------------------------------------------|
| GET    | `/`          | HTML view of all articles; filter with `?source=`     |
| GET    | `/articles`  | JSON array of articles; optional `?source=` filter    |
| GET    | `/rss`       | RSS feed (`application/rss+xml`)                      |

**Source filter values**: `hackernews`, `reddit`, `bbc`

**Example**:
```
GET /articles?source=hackernews
GET /rss
```

**Background Job**: A cron task runs every day at 08:00 UTC to re-fetch and refresh articles from all sources.

### Python Flask Server (Port 5000)

| Method | Route      | Description                              |
|--------|------------|------------------------------------------|
| GET    | `/latest`  | Returns aggregated articles as JSON      |

---

## 6. Tech Stack

### Node.js
| Package         | Role                            |
|-----------------|---------------------------------|
| Express.js      | Web framework & routing         |
| better-sqlite3  | SQLite database (synchronous)   |
| EJS             | HTML templating                 |
| Axios           | HTTP requests to external APIs  |
| rss-parser      | Parse RSS/Atom feeds            |
| rss             | Generate RSS feed output        |
| node-cron       | Schedule background fetch jobs  |

### Python
| Package         | Role                                |
|-----------------|-------------------------------------|
| Flask           | Web framework for /latest endpoint  |
| SQLAlchemy      | ORM for database models & queries   |
| Requests        | HTTP client for static sources      |
| BeautifulSoup4  | HTML parsing (BBC/CNN adapters)     |
| Selenium        | Browser automation for JS-rendered pages |

---

## 7. Running the Project

### Prerequisites

- **Node.js** >= 18.x and **npm**
- **Python** >= 3.10 and **pip**

---

### Run the Node.js Server

```bash
# 1. Install dependencies
npm install

# 2. Start the server
npm start
# or directly:
node server.js
```

Server starts at: `http://localhost:3000`

On startup it will:
- Create/open the SQLite database (`bdd.db`)
- Fetch articles from all sources immediately
- Schedule a daily refresh at 08:00 UTC

---

### Run the Python Implementation

```bash
# 1. (Recommended) Create a virtual environment
python3 -m venv venv
source venv/bin/activate          # macOS/Linux
# venv\Scripts\activate           # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the scraper pipeline
python src/main.py

# 4. (Optional) Run the Flask web server
python -c "from src.web.web_server import app; app.run(port=5000)"
```

Flask server starts at: `http://localhost:5000`

---

### Quick Test Commands

```bash
# Fetch all articles as JSON (Node.js server must be running)
curl http://localhost:3000/articles

# Fetch only HackerNews articles
curl "http://localhost:3000/articles?source=hackernews"

# Fetch RSS feed
curl http://localhost:3000/rss

# Fetch from Python Flask server
curl http://localhost:5000/latest
```

---

### Common Issues

| Problem                         | Fix                                                    |
|---------------------------------|--------------------------------------------------------|
| `Cannot find module 'express'`  | Run `npm install` first                                |
| `ModuleNotFoundError: flask`    | Run `pip install -r requirements.txt` (in venv)        |
| Port already in use (3000/5000) | Kill the old process: `lsof -ti:3000 \| xargs kill`   |
| Selenium errors                 | Ensure ChromeDriver is installed and matches Chrome version |

---

## 8. Project Structure

```
BDD/
├── server.js              Node.js entry point
├── fetcher.js             Fetches from all sources
├── normalizer.js          Maps raw responses → Article
├── storage.js             SQLite read/write
├── package.json           Node.js dependencies
├── requirements.txt       Python dependencies
├── bdd.db                 SQLite database (auto-created)
│
├── sources/               Per-source Node.js fetchers
│   ├── hackernews.js
│   ├── reddit.js
│   └── rss.js
│
├── views/
│   └── index.ejs          HTML template
│
└── src/                   Python implementation
    ├── main.py
    ├── web/web_server.py
    ├── scrapers/
    ├── strategies/
    ├── adapters/
    ├── decorators/
    ├── managers/
    ├── components/
    ├── database/
    └── models/
```

---

## Presentation Flow (Suggested)

1. **Intro** — What problem does BDD solve? (unified news reader)
2. **Demo** — Start Node server, open browser, show HTML view + source filter
3. **API Demo** — `curl /articles` and `curl /rss` in terminal
4. **Architecture** — Walk through the two-layer design (Node prototype → Python refactor)
5. **Design Patterns** — Show one pattern in code (e.g., Adapter: how BBCAdapter normalizes RSS into Article)
6. **Data Model** — Show Article schema and database models
7. **Q&A**
