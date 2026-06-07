import 'dotenv/config';
import express from 'express';
import cron from 'node-cron';
import { config } from './config';
import { runMigrations } from './db/migrations';
import { fetchAll } from './services/aggregator.service';
import router from './routes';
import { errorHandler } from './middleware/error';

const app = express();

app.set('view engine', 'ejs');
app.set('views', './views');
app.use(express.json());

app.use(router);
app.use(errorHandler);

runMigrations();
fetchAll();
cron.schedule(config.cronSchedule, fetchAll);

app.listen(config.port, () => {
  console.log(`[server] http://localhost:${config.port}`);
});
