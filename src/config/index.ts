import 'dotenv/config';

export const config = {
  port: Number(process.env.PORT) || 3000,
  dbPath: process.env.DB_PATH || 'bdd.db',
  cronSchedule: process.env.CRON_SCHEDULE || '0 8 * * *',
  siteUrl: process.env.SITE_URL || 'http://localhost:3000',
} as const;
