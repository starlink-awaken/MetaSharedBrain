"""
Argus: Scout Agent Implementation.
Location: 08-infrastructure/02-systems/argus/scout.py
Description: Fetches content from external sources (RSS, etc.).
"""

import ssl
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

# Bypass SSL verification for prototype (simplicity)
ssl._create_default_https_context = ssl._create_unverified_context


class Scout:
    def __init__(self, config_path: str):
        self.config_path = Path(config_path)
        self.sources = self._load_config()

    def _load_config(self) -> list[dict]:
        if not self.config_path.exists():
            print(f"[Scout] Config not found: {self.config_path}")
            return []
        with open(self.config_path) as f:
            config = yaml.safe_load(f)
            return config.get("sources", [])

    def fetch_all(self) -> list[dict]:
        """Fetch items from all sources."""
        all_items = []
        for source in self.sources:
            print(f"[Scout] Fetching {source['name']} ({source['url']})...")
            try:
                items = self._fetch_rss(source["url"])
                # Add source metadata
                for item in items:
                    item["source"] = source["name"]
                    item["tags"] = source.get("tags", [])
                all_items.extend(items)
            except Exception as e:
                print(f"[Scout] Error fetching {source['name']}: {e}")
        return all_items

    def _fetch_rss(self, url: str) -> list[dict]:
        """Basic RSS/Atom fetcher using standard library."""
        items = []
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                xml_content = response.read()
                root = ET.fromstring(xml_content)

                # Handle RSS 2.0
                for item in root.findall(".//item"):
                    title = (
                        item.find("title").text if item.find("title") is not None else "No Title"
                    )
                    link = item.find("link").text if item.find("link") is not None else ""
                    description = (
                        item.find("description").text
                        if item.find("description") is not None
                        else ""
                    )
                    items.append(
                        {"title": title, "link": link, "summary": description, "raw": description}
                    )

                # Handle Atom (if RSS yielded nothing, try Atom structure)
                if not items:
                    ns = {"atom": "http://www.w3.org/2005/Atom"}
                    for entry in root.findall("atom:entry", ns):
                        title = entry.find("atom:title", ns).text
                        link_elem = entry.find("atom:link", ns)
                        link = link_elem.attrib.get("href") if link_elem is not None else ""
                        summary = (
                            entry.find("atom:summary", ns).text
                            if entry.find("atom:summary", ns) is not None
                            else ""
                        )
                        items.append(
                            {"title": title, "link": link, "summary": summary, "raw": summary}
                        )

        except Exception as e:
            print(f"[Scout] RSS Parse Error for {url}: {e}")

        return items


if __name__ == "__main__":
    # Test run
    import os

    config = os.path.join(os.path.dirname(__file__), "watchlist.yaml")
    scout = Scout(config)
    items = scout.fetch_all()
    print(f"Fetched {len(items)} items.")
    for item in items[:3]:
        print(f"- {item['title']} ({item['link']})")
