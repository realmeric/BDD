const Parser = require("rss-parser");
const parser = new Parser({
  timeout: 10000,
  headers: { "User-Agent": "BBD/1.0" },
});

async function fetchRssFeed(url) {
  const feed = await parser.parseURL(url);
  return feed;
}

module.exports = {
  fetchRssFeed,
};
