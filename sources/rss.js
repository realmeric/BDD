const Parser = require("rss-parser");
const parser = new Parser();

async function fetchRssFeed(url) {
  const feed = await parser.parseURL(url);
  return feed;
}

module.exports = {
  fetchRssFeed,
};
