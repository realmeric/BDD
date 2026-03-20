const reddit = require("./sources/reddit");
const hackerNews = require("./sources/hackernews");
const { normalizeReddit } = require("./normalizer");
const { normalizeStory } = require("./normalizer");
const { saveArticle } = require("./storage");

function fetchAll() {
  hackerNews.getTopStories().then((stories) => {
    const normalized = stories.map((story) =>
      normalizeStory(story, "hackernews"),
    );
    normalized.forEach(saveArticle);
    console.log("saved", normalized.length, "articles");
  });

  reddit.getTopPosts("programming").then((posts) => {
    const normalized = posts.map(normalizeReddit);
    normalized.forEach(saveArticle);
    console.log("saved", normalized.length, "articles");
  });
}

module.exports = { fetchAll };
