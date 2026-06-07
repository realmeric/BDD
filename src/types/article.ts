export type Source = 'hackernews' | 'reddit' | 'bbc';

export interface Article {
  id: string;
  title: string;
  url: string | null;
  author: string | null;
  score: number;
  publishedAt: Date | string;
  source: Source;
}
