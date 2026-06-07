import { Router } from 'express';
import RSS from 'rss';
import { getArticles } from '../services/article.service';
import { config } from '../config';

const router = Router();

router.get('/articles', (req, res) => {
  const source = req.query.source as string | undefined;
  const sort   = req.query.sort   as string | undefined;
  res.json(getArticles(source, sort));
});

router.get('/health', (_req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

router.get('/rss', (_req, res) => {
  const feed = new RSS({
    title: 'BDD Feed',
    feed_url: `${config.siteUrl}/api/v1/rss`,
    site_url: config.siteUrl,
    description: 'BDD news aggregator',
  });

  getArticles().forEach((article) => {
    feed.item({
      title: article.title,
      url: article.url ?? '',
      description: article.title,
      author: article.author ?? undefined,
      date: article.publishedAt,
    });
  });

  res.set('Content-Type', 'application/rss+xml');
  res.send(feed.xml());
});

export default router;
