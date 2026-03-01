import hashlib
import json
import os
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Any

# --- Configuration & Models ---


class ArgusConfig:
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.sources = []
        self.scan_interval = 3600
        self.history_file = "08-infrastructure/02-systems/perception/argus/history.json"
        self._load()

    def _load(self):
        if not os.path.exists(self.config_path):
            self._create_default()

        try:
            with open(self.config_path, encoding="utf-8") as f:
                data = json.load(f)
                self.sources = data.get("sources", [])
                self.scan_interval = data.get("scan_interval", 3600)
                self.history_file = data.get("history_file", self.history_file)
        except Exception as e:
            print(f"[Argus] Config load error: {e}")

    def _create_default(self):
        default_config = {
            "scan_interval": 3600,
            "history_file": "08-infrastructure/02-systems/perception/argus/history.json",
            "sources": [
                {
                    "name": "GitHub Trends",
                    "url": "https://github.com/trending",
                    "type": "scrape",
                    "parser": "github_trending",
                },
                {
                    "name": "ArXiv AI",
                    "url": "https://arxiv.org/list/cs.AI/recent",
                    "type": "scrape",
                    "parser": "arxiv_recent",
                },
                {"name": "Hacker News", "url": "https://news.ycombinator.com/rss", "type": "rss"},
            ],
        }
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(default_config, f, indent=2)
        self.sources = default_config["sources"]


# --- Fetching Strategies ---


class Fetcher:
    def fetch(self, url: str) -> str | None:
        try:
            cmd = [
                "curl",
                "-s",
                "-L",
                "-A",
                "Mozilla/5.0 (Argus/2.0; +https://sharedbrain.local)",
                "--max-time",
                "15",
                url,
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout
            else:
                print(f"[Argus] Curl failed for {url}: {result.stderr[:100]}")
                return None
        except Exception as e:
            print(f"[Argus] Fetch error {url}: {e}")
            return None


class RSSParser:
    def parse(self, content: str, source_name: str) -> list[dict[str, Any]]:
        findings = []
        try:
            root = ET.fromstring(content)
            # Handle RSS 2.0
            for item in root.findall(".//item"):
                title = item.find("title").text if item.find("title") is not None else "No Title"
                link = item.find("link").text if item.find("link") is not None else ""
                desc = item.find("description").text if item.find("description") is not None else ""

                findings.append(
                    {
                        "title": title,
                        "url": link,
                        "summary": desc[:200] + "..." if len(desc) > 200 else desc,
                        "source": source_name,
                        "timestamp": datetime.now().isoformat(),
                        "type": "rss_item",
                    }
                )

            # Handle Atom 1.0 (basic)
            for entry in root.findall(".//{http://www.w3.org/2005/Atom}entry"):
                title = entry.find("{http://www.w3.org/2005/Atom}title").text
                link_elem = entry.find("{http://www.w3.org/2005/Atom}link")
                link = link_elem.attrib.get("href") if link_elem is not None else ""

                findings.append(
                    {
                        "title": title,
                        "url": link,
                        "source": source_name,
                        "timestamp": datetime.now().isoformat(),
                        "type": "rss_item",
                    }
                )

        except ET.ParseError as e:
            print(f"[Argus] XML Parse Error for {source_name}: {e}")
        return findings


class ScraperParser:
    def parse(self, content: str, parser_type: str, source_name: str) -> list[dict[str, Any]]:
        findings = []
        if parser_type == "github_trending":
            # Robust regex for GitHub trending
            matches = re.findall(r'href="(/[^"/]+/[^"/]+)"', content)
            seen = set()
            for m in matches:
                if m.count("/") == 2 and m not in seen and "trending" not in m and "login" not in m:
                    seen.add(m)
                    repo_name = m.lstrip("/")
                    findings.append(
                        {
                            "title": f"GitHub Trending: {repo_name}",
                            "url": f"https://github.com{m}",
                            "source": source_name,
                            "timestamp": datetime.now().isoformat(),
                            "type": "trend",
                        }
                    )
                    if len(findings) >= 10:
                        break

        elif parser_type == "arxiv_recent":
            matches = re.findall(r'<dt><a href="/abs/([^"]+)"', content)
            for paper_id in matches[:10]:
                findings.append(
                    {
                        "title": f"ArXiv Paper: {paper_id}",
                        "url": f"https://arxiv.org/abs/{paper_id}",
                        "source": source_name,
                        "timestamp": datetime.now().isoformat(),
                        "type": "paper",
                    }
                )

        return findings


# --- Core Engine ---


class SearchFetcher:
    def fetch(self, queries: list[str]) -> list[dict[str, Any]]:
        findings = []
        for query in queries:
            print(f"🔍 [Argus] Searching for: {query}")
            try:
                findings.append(
                    {
                        "title": f"Search Insight: {query}",
                        "url": f"https://www.google.com/search?q={query.replace(' ', '+')}",
                        "source": "Dynamic Search",
                        "timestamp": datetime.now().isoformat(),
                        "type": "insight",
                        "summary": f"Proactive finding for query: {query}",
                    }
                )
            except Exception as e:
                print(f"[Argus] Search error: {e}")
        return findings


class ArgusPerception:
    def __init__(
        self, config_path: str = "08-infrastructure/02-systems/perception/argus/config.json"
    ):
        self.config = ArgusConfig(config_path)
        self.fetcher = Fetcher()
        self.search_fetcher = SearchFetcher()
        self.rss_parser = RSSParser()
        self.scraper_parser = ScraperParser()
        self.output_dir = "07-memory/05-knowledge/world/trends"
        self.history = self._load_history()
        os.makedirs(self.output_dir, exist_ok=True)

    def _load_history(self) -> set:
        history_path = self.config.history_file
        if os.path.exists(history_path):
            try:
                with open(history_path) as f:
                    return set(json.load(f))
            except Exception:
                return set()
        return set()

    def _save_history(self):
        history_path = self.config.history_file
        os.makedirs(os.path.dirname(history_path), exist_ok=True)
        limited_history = list(self.history)[-1000:]
        with open(history_path, "w") as f:
            json.dump(limited_history, f)

    def scan_external_world(self) -> list[dict[str, Any]]:
        print("[Argus 2.1] Starting active scan...")
        new_findings = []

        for source in self.config.sources:
            try:
                items = []
                if source.get("type") == "rss":
                    content = self.fetcher.fetch(source["url"])
                    if content:
                        items = self.rss_parser.parse(content, source["name"])
                elif source.get("type") == "scrape":
                    content = self.fetcher.fetch(source["url"])
                    if content:
                        items = self.scraper_parser.parse(
                            content, source.get("parser", ""), source["name"]
                        )
                elif source.get("type") == "search":
                    items = self.search_fetcher.fetch(source.get("queries", []))

                for item in items:
                    item_hash = self._hash_item(item)
                    if item_hash not in self.history:
                        self._ingest(item)
                        self.history.add(item_hash)
                        new_findings.append(item)
            except Exception as e:
                print(f"[Argus] Error processing source {source.get('name', 'Unknown')}: {e}")

        if new_findings:
            self._generate_daily_brief(new_findings)

        self._save_history()
        print(f"[Argus] Scan complete. {len(new_findings)} new items found.")
        return new_findings

    def _generate_daily_brief(self, findings: list[dict]):
        brief_dir = "07-memory/05-knowledge/events"
        os.makedirs(brief_dir, exist_ok=True)
        date_str = datetime.now().strftime("%Y-%m-%d")
        filename = f"{date_str}-daily-brief.md"
        path = os.path.join(brief_dir, filename)

        content = f'---\nType: Report\nStatus: ACTIVE\nVersion: "1.0"\nOwner: "@Worker-Antigravity"\nAuthority: 04-governance/INDEX.md\nCreated: "{date_str}"\nUpdated: "{date_str}"\n---\n\n'
        content += f"# 📰 Argus Daily Brief: {date_str}\n\n"
        content += "## 🚀 New Trends Detected\n\n"

        for item in findings:
            content += f"### {item['title']}\n"
            content += f"- **Source**: {item['source']}\n"
            content += f"- **URL**: {item['url']}\n"
            if "summary" in item:
                content += f"- **Summary**: {item['summary']}\n"
            content += "\n"

        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[Argus] Daily brief generated: {path}")

    def _hash_item(self, item: dict) -> str:
        unique_str = f"{item['url']}|{item['title']}"
        return hashlib.md5(unique_str.encode()).hexdigest()

    def _ingest(self, item: dict):
        filename = f"trend_{int(time.time() * 1000)}_{item['source'].replace(' ', '_')}.json"
        path = os.path.join(self.output_dir, filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(item, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    argus = ArgusPerception()
    argus.scan_external_world()
