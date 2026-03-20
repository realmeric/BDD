const reddit = require("./sources/reddit");
const { normalizeReddit } = require("./normalizer");
const { saveArticle } = require("./storage");
const { initDB } = require("./storage");

initDB();

reddit.getTopPosts("programming").then((posts) => {
  const normalized = posts.map(normalizeReddit);
  normalized.forEach(saveArticle);
  console.log("saved", normalized.length, "articles");
});
