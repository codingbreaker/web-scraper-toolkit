"""
web-scraper-toolkit
Reusable web scraping utilities — fetch, parse, extract, export.
"""

import csv
import json
import time
import random
from urllib.parse import urljoin, urlparse
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from html.parser import HTMLParser


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/118.0.0.0 Safari/537.36",
]


def fetch(url: str, retries: int = 3, delay: float = 1.0) -> str | None:
    """Fetch HTML from a URL with retry logic and random user agent."""
    headers = {"User-Agent": random.choice(USER_AGENTS)}
    for attempt in range(retries):
        try:
            req = Request(url, headers=headers)
            with urlopen(req, timeout=10) as resp:
                return resp.read().decode("utf-8", errors="ignore")
        except (HTTPError, URLError) as e:
            print(f"[attempt {attempt+1}] {url} — {e}")
            if attempt < retries - 1:
                time.sleep(delay * (attempt + 1))
    return None


class LinkParser(HTMLParser):
    def __init__(self, base_url: str):
        super().__init__()
        self.base_url = base_url
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            attrs = dict(attrs)
            href = attrs.get("href", "")
            if href and not href.startswith(("#", "mailto:", "javascript:")):
                full = urljoin(self.base_url, href)
                self.links.append(full)


class TextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self._capture = True
        self._skip_tags = {"script", "style", "head", "meta", "link"}
        self.text_parts = []

    def handle_starttag(self, tag, attrs):
        if tag in self._skip_tags:
            self._capture = False

    def handle_endtag(self, tag):
        if tag in self._skip_tags:
            self._capture = True

    def handle_data(self, data):
        if self._capture:
            stripped = data.strip()
            if stripped:
                self.text_parts.append(stripped)


class MetaParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            name = attrs.get("name") or attrs.get("property", "")
            content = attrs.get("content", "")
            if name and content:
                self.meta[name] = content

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title = data.strip()


def extract_links(html: str, base_url: str) -> list[str]:
    parser = LinkParser(base_url)
    parser.feed(html)
    return list(set(parser.links))


def extract_text(html: str) -> str:
    parser = TextParser()
    parser.feed(html)
    return "\n".join(parser.text_parts)


def extract_meta(html: str) -> dict:
    parser = MetaParser()
    parser.feed(html)
    return {"title": parser.title, **parser.meta}


def scrape_site(url: str) -> dict:
    """Scrape a single page — returns links, text, and meta."""
    html = fetch(url)
    if not html:
        return {}
    return {
        "url": url,
        "meta": extract_meta(html),
        "links": extract_links(html, url),
        "text": extract_text(html)[:2000],
    }


def export_json(data: list[dict], filename: str):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"[exported] {filename}")


def export_csv(data: list[dict], filename: str):
    if not data:
        return
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"[exported] {filename}")


if __name__ == "__main__":
    import sys
    url = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    result = scrape_site(url)
    if result:
        print(f"Title   : {result['meta'].get('title', 'N/A')}")
        print(f"Links   : {len(result['links'])}")
        print(f"Text    : {len(result['text'])} chars")
        export_json([result], "output.json")
