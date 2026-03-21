const Database = require("better-sqlite3");
const db = new Database("bdd.db");

function initDB() {
  db.exec(`CREATE TABLE IF NOT EXISTS articles (
    id TEXT PRIMARY KEY,
    title TEXT,
    url TEXT,
    author TEXT,
    score INTEGER,
    publishedAt TEXT,
    source TEXT
  )`);
}

function saveArticle(article) {
  const stmt = db.prepare(
    "INSERT OR IGNORE INTO articles (id, title, url, author, score, publishedAt, source) VALUES (?, ?, ?, ?, ?, ?, ?)",
  );
  stmt.run(
    article.id,
    article.title,
    article.url,
    article.author,
    article.score,
    article.publishedAt.toISOString(),
    article.source,
  );
}

function getArticles(source) {
  if (source) {
    const stmt = db.prepare("SELECT * FROM articles WHERE source = ?");
    return stmt.all(source);
  } else {
    const stmt = db.prepare("SELECT * FROM articles");
    return stmt.all();
  }
}

module.exports = {
  initDB,
  saveArticle,
  getArticles,
};
