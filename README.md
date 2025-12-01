## tuoitre-crawler

Simple Selenium-based crawler that fetches articles from "Tuổi Trẻ Online", serializes them to `data/posts.json`, and optionally downloads referenced media (images, audio, video) for offline use.

### Requirements
- Python 3.13+
- Google Chrome + matching chromedriver (handled automatically by Selenium Manager)
- `uv` (optional but recommended) to install dependencies declared in `pyproject.toml`

### Setup
```bash
uv sync           # install deps into .venv
uv sync --dev     # install development dependency (ruff, pytest)
```

### How to Run
```bash
uv run python main.py
```

This iterates all predefined categories, gathers post metadata/content, and writes aggregated JSON to `data/posts.json`. A progress bar from `tqdm` shows crawl status.

Then the `ResourceDownloader` class reads `data/posts.json`, downloads image/audio/video URLs, stores them under `resources/`, and annotates the JSON with local paths.

### Tests
```bash
uv run pytest -s
```
Unit tests cover the crawler helpers and resource downloader. Use `-s` to view Selenium logging when needed.

### Project Layout
- `crawler/tuoitre.py` — Selenium logic for Tuổi Trẻ pages (categories, posts, comments)
- `main.py` — entry point to crawl categories and build `posts.json`
- `resources_handling/resources.py` — media download workflow
- `test/` — pytest suite

### Notes
- Default Chrome runs headless. Remove `--headless=new` in `TuoiTreCrawler` if you need to watch the browser.
- The crawler is polite by design (limited posts per category); adjust `max_posts` thoughtfully to avoid overwhelming the site. Expect longer runtimes (about 40 minutes for 10 categories × 10 pages).
