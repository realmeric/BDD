import { Router } from 'express';
import { getArticles } from '../services/article.service';

const router = Router();

router.get('/', (req, res) => {
  const source = req.query.source as string | undefined;
  const sort   = req.query.sort   as string | undefined;
  const articles = getArticles(source, sort);
  res.render('index', { articles, source, sort });
});

export default router;
