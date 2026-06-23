# web-scraper-toolkit

Reusable web scraping utilities built on Python stdlib only. No external dependencies.

## Features

- Fetch HTML with retry logic and random user agents
- Extract all links from a page
- Extract clean text (strips scripts, styles, tags)
- Extract meta tags and page title
- Export to JSON or CSV

## Usage

```bash
python scraper.py https://example.com
```

## API

```python
from scraper import fetch, extract_links, extract_text, extract_meta, export_json

html = fetch("https://example.com")
links = extract_links(html, "https://example.com")
text  = extract_text(html)
meta  = extract_meta(html)
export_json([{"url": "...", "links": links}], "output.json")
```

## Requirements

Python 3.8+ — no pip installs needed.
