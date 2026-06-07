import xml.etree.ElementTree as ET
from typing import List

from .base_scraper import BaseScraper
from ..models.article import Article


class RssScraper(BaseScraper):
    """Template Method specialisation for RSS/Atom feeds.

    Overrides _parse to split the XML into individual entry dicts
    and calls the adapter once per item instead of once per page.
    """

    _RSS_NS = {
        "media": "http://search.yahoo.com/mrss/",
        "dc": "http://purl.org/dc/elements/1.1/",
        "atom": "http://www.w3.org/2005/Atom",
    }

    def _parse(self, data: str) -> List[Article]:
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            return []

        # Support RSS 2.0 (<item>) and Atom (<entry>)
        ns = ""
        items = root.findall(".//item")
        if not items:
            ns = "atom:"
            items = root.findall(f".//{{{self._RSS_NS['atom']}}}entry")

        articles: List[Article] = []
        for item in items:
            entry = self._element_to_dict(item)
            try:
                article = self._adapter.adapt(entry)
                articles.append(article)
            except Exception:
                continue
        return articles

    def _element_to_dict(self, element: ET.Element) -> dict:
        """Flatten an RSS <item> or Atom <entry> into a plain dict."""
        d: dict = {}
        for child in element:
            # Strip namespace prefix for convenience
            tag = child.tag.split("}")[-1] if "}" in child.tag else child.tag
            text = (child.text or "").strip()
            if tag and text:
                d[tag] = text
        # Normalise common field names
        if "link" not in d:
            # Atom uses <link href="..."/>
            link_el = element.find("{http://www.w3.org/2005/Atom}link")
            if link_el is not None:
                d["link"] = link_el.get("href", "")
        if "published" not in d and "pubDate" in d:
            d["published"] = d["pubDate"]
        if "published" not in d and "updated" in d:
            d["published"] = d["updated"]
        return d
