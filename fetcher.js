const reddit = require("./sources/reddit");
const hackerNews = require("./sources/hackernews");
const rss = require("./sources/rss");
const {
  normalizeReddit,
  normalizeRss,
  normalizeStory,
} = require("./normalizer");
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
    const normalized = posts.map((post) => normalizeReddit(post, "reddit"));
    normalized.forEach(saveArticle);
    console.log("saved", normalized.length, "articles");
  });

  rss.fetchRssFeed("https://hnrss.org/frontpage").then((feed) => {
    const normalized = feed.items.map((item) => normalizeRss(item, "rss"));
    normalized.forEach(saveArticle);
    console.log("saved", normalized.length, "articles");
  });
}

module.exports = { fetchAll };
