const axios = require("axios");

const hackernews = {
  getTop10: async () => {
    const response = await axios.get(
      "https://hacker-news.firebaseio.com/v0/topstories.json",
    );
    return response.data.slice(0, 10);
  },
  fetchStory: async (id) => {
    const response = await axios.get(
      `https://hacker-news.firebaseio.com/v0/item/${id}.json`,
    );
    return response.data;
  },
  getTopStories: async () => {
    const ids = await hackernews.getTop10();
    const stories = await Promise.all(ids.map(hackernews.fetchStory));
    return stories;
  },
};

module.exports = hackernews;
