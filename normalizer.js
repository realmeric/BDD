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
module.exports = { normalizeStory };
