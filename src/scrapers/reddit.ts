import axios from 'axios';
import type { Article } from '../types/article';

export async function fetchTopPosts(subreddit = 'programming'): Promise<Article[]> {
  const { data } = await axios.get(
    `https://www.reddit.com/r/${subreddit}/top.json?limit=10&t=day`,
    { headers: { 'User-Agent': 'BDD/2.0' } }
  );
  return data.data.children.map((child: any) => {
    const p = child.data;
    return {
      id: String(p.id),
      title: p.title,
      url: p.url ?? null,
      score: p.score ?? 0,
      author: p.author ?? null,
      publishedAt: new Date(p.created_utc * 1000),
      source: 'reddit' as const,
    };
  });
}
