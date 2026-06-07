import Parser from 'rss-parser';
import type { Article, Source } from '../types/article';

const parser = new Parser({ timeout: 10000, headers: { 'User-Agent': 'BDD/2.0' } });

export async function fetchFeed(url: string, source: Source = 'bbc'): Promise<Article[]> {
  const feed = await parser.parseURL(url);
  return feed.items.map((item) => ({
    id: item.guid ?? item.link ?? item.title ?? String(Date.now()),
    title: item.title ?? 'Untitled',
    url: item.link ?? null,
    score: 0,
    author: item.creator ?? null,
    publishedAt: item.isoDate ? new Date(item.isoDate) : new Date(),
    source,
  }));
}
