import { db } from './client';

export function runMigrations(): void {
  db.exec(`
    CREATE TABLE IF NOT EXISTS articles (
      id          TEXT PRIMARY KEY,
      title       TEXT NOT NULL,
      url         TEXT,
      author      TEXT,
      score       INTEGER DEFAULT 0,
      publishedAt TEXT,
      source      TEXT NOT NULL
    )
  `);
}
