const hackernews = require("./sources/hackernews");
const normalizer = require("./normalizer");
const storage = require("./storage");

storage.initDB();
hackernews.getTopStories().then((stories) => {
  const normalized = stories.map((s) =>
    normalizer.normalizeStory(s, "hackernews"),
  );
  normalized.forEach(storage.saveArticle);
  console.log("saved", normalized.length, "articles");
});
