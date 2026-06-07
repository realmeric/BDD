import axios from 'axios';
import type { Article } from '../types/article';

const BASE = 'https://hacker-news.firebaseio.com/v0';

async function fetchStory(id: number): Promise<Article> {
  const { data } = await axios.get(`${BASE}/item/${id}.json`);
  return {
    id: String(data.id),
    title: data.title,
    url: data.url ?? null,
    score: data.score ?? 0,
    author: data.by ?? null,
    publishedAt: new Date(data.time * 1000),
    source: 'hackernews',
  };
}

export async function fetchTopStories(): Promise<Article[]> {
  const { data: ids } = await axios.get<number[]>(`${BASE}/topstories.json`);
  return Promise.all(ids.slice(0, 10).map(fetchStory));
}
