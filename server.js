const storage = require("./storage");
const rss = require("rss");
const express = require("express");
const app = express();
const port = 3000;
storage.initDB();
const fetcher = require("./fetcher");
fetcher.fetchAll();

app.get("/", (req, res) => {
  const articles = storage.getArticles();
  const items = articles
    .map(
      (a) => `
    <li>
      <a href="${a.url}">${a.title}</a>
      <small> — ${a.author} · ${a.publishedAt}</small>
    </li>
  `,
    )
    .join("");

  res.send(`
    <html>
      <body>
        <h1>BBD</h1>
        <ul>${items}</ul>
      </body>
    </html>
  `);
});

app.get("/articles", (req, res) => {
  res.send(storage.getArticles());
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
