import { db } from '../db/client';
import type { Article } from '../types/article';

const SORT_MAP: Record<string, string> = {
  date:  'publishedAt DESC',
  score: 'score DESC',
  title: 'title ASC',
};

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

export function getArticles(source?: string, sort = 'date'): Article[] {
  const orderBy = SORT_MAP[sort] ?? SORT_MAP.date;
  const sourceClause = source ? 'AND source = ?' : '';
  const params: unknown[] = source ? [source] : [];

  // Window function deduplicates rows with identical URLs (same story from different fetches).
  // COALESCE(url, id) so URL-less articles (Ask HN etc.) don't all collapse into one row.
  return db.prepare(`
    WITH deduped AS (
      SELECT *,
             ROW_NUMBER() OVER (
               PARTITION BY COALESCE(url, id)
               ORDER BY publishedAt DESC
             ) AS rn
      FROM articles
      WHERE 1=1 ${sourceClause}
    )
    SELECT id, title, url, author, score, publishedAt, source
    FROM deduped
    WHERE rn = 1
    ORDER BY ${orderBy}
  `).all(...params) as Article[];
}
