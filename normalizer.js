function normalizeStory(story, source) {
  return {
    id: story.id,
    title: story.title,
    url: story.url,
    score: story.score,
    author: story.by,
    publishedAt: new Date(story.time * 1000),
    source: source,
  };
}

function normalizeReddit(posts, source) {
  return {
    id: posts.id,
    title: posts.title,
    url: posts.url,
    score: posts.score,
    author: posts.author,
    publishedAt: new Date(posts.created_utc * 1000),
    source: source,
  };
}

function normalizeRss(feed, source) {
  return {
    id: feed.guid,
    title: feed.title,
    url: feed.link,
    score: 0,
    author: feed.creator,
    publishedAt: new Date(feed.isoDate),
    source: source,
  };
}

module.exports = { normalizeStory, normalizeReddit, normalizeRss };
