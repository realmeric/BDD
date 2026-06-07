const storage = require("./storage");
const fetcher = require("./fetcher");
const cron = require("node-cron");
const rss = require("rss");
const express = require("express");
const app = express();
const port = 3000;
storage.initDB();
fetcher.fetchAll();
cron.schedule("0 8 * * *", fetcher.fetchAll);

app.set("view engine", "ejs");
app.set("views", "./views");

app.get("/", (req, res) => {
  const source = req.query.source;
  const articles = storage.getArticles(source);
  res.render("index", { articles, source });
});

app.get("/articles", (req, res) => {
  const source = req.query.source;
  res.send(storage.getArticles(source));
});

app.get("/rss", (req, res) => {
  var feed = new rss({
    title: "BDD Feed",
    feed_url: "http://localhost:3000/rss",
    site_url: "http://localhost:3000",
    description: "BDD articles feed",
  });

  const articles = storage.getArticles();
  articles.forEach((article) => {
    feed.item({
      title: article.title,
      link: article.url,
      author: article.author,
      date: article.publishedAt,
    });
  });

  var xml = feed.xml();
  res.set("Content-Type", "application/rss+xml");
  res.send(xml);
});

app.listen(port, () => {
  console.log(`Server running at http://localhost:${port}`);
});
