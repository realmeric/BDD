import { fetchTopStories } from '../scrapers/hackernews';
import { fetchTopPosts } from '../scrapers/reddit';
import { fetchFeed } from '../scrapers/rss';
import { saveArticle } from './article.service';

type FetchJob = { name: string; run: () => Promise<void> };

const jobs: FetchJob[] = [
  {
    name: 'hackernews',
    run: async () => {
      const articles = await fetchTopStories();
      articles.forEach(saveArticle);
      console.log(`[hackernews] saved ${articles.length} articles`);
    },
  },
  {
    name: 'reddit',
    run: async () => {
      const articles = await fetchTopPosts();
      articles.forEach(saveArticle);
      console.log(`[reddit] saved ${articles.length} articles`);
    },
  },
  {
    name: 'bbc',
    run: async () => {
      const articles = await fetchFeed('http://feeds.bbci.co.uk/news/rss.xml', 'bbc');
      articles.forEach(saveArticle);
      console.log(`[bbc] saved ${articles.length} articles`);
    },
  },
];

export async function fetchAll(): Promise<void> {
  const results = await Promise.allSettled(jobs.map((j) => j.run()));
  results.forEach((result, i) => {
    if (result.status === 'rejected') {
      console.error(`[${jobs[i].name}] failed:`, (result.reason as Error)?.message);
    }
  });
}
