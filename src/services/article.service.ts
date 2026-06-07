import { db } from '../db/client';
import type { Article } from '../types/article';

export function saveArticle(article: Article): void {
  db.prepare(
    `INSERT OR IGNORE INTO articles
       (id, title, url, author, score, publishedAt, source)
     VALUES (?, ?, ?, ?, ?, ?, ?)`
  ).run(
    article.id,
    article.title,
    article.url,
    article.author,
    article.score,
    article.publishedAt instanceof Date
      ? article.publishedAt.toISOString()
      : article.publishedAt,
    article.source
  );
}

export function getArticles(source?: string): Article[] {
  if (source) {
    return db
      .prepare('SELECT * FROM articles WHERE source = ? ORDER BY publishedAt DESC')
      .all(source) as Article[];
  }
  return db
    .prepare('SELECT * FROM articles ORDER BY publishedAt DESC')
    .all() as Article[];
}
