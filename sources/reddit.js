const axios = require("axios");

async function getTopPosts(subreddit) {
  const response = await axios.get(
    `https://www.reddit.com/r/${subreddit}/top.json?limit=10&t=day`,
  );
  return response.data.data.children.map((post) => post.data);
}

module.exports = {
  getTopPosts,
};
