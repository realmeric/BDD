const hackernews = require("./sources/hackernews");
const normalizer = require("./normalizer");

hackernews.getTopStories().then((stories) => {
  const normalizedStories = stories.map((story) =>
    normalizer.normalizeStory(story, "hackernews"),
  );
  console.log(normalizedStories);
});
