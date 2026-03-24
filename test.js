const rss = require("./sources/rss");
rss.fetchRssFeed("https://hnrss.org/frontpage").then(console.log);
