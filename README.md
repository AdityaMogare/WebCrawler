# Web Crawler Demo System

A modular web crawler system designed for scraping film industry data from various sources including IMDb, Variety, LinkedIn, and film festivals.

## Architecture

The system is built with three main modules:

### 1. Scheduler Module
- Defines crawl frequency using cron-like scheduling
- Manages scraping jobs and outreach batches
- Supports both immediate and scheduled execution

### 2. Crawler Module
- **Site Catalog**: Predefined list of target sites (IMDb, Variety, LinkedIn, etc.)
- **Spider Framework**: Scrapy-based spiders for site-specific crawling
- **Headless Browser**: Selenium/Playwright for JavaScript-rendered pages
- **Ethics & Compliance**: Respects robots.txt, rate limiting, IP rotation

### 3. Parser & Cleaner Module
- **HTML Extraction**: BeautifulSoup/XPath for data extraction
- **Regex Filters**: Email and phone number pattern matching
- **Deduplication**: Fuzzy matching to prevent duplicate entries

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Run the demo:
```bash
python main.py
```

## Features

- **Ethical Crawling**: Respects robots.txt and implements rate limiting
- **Modular Design**: Easy to extend with new sites and parsers
- **Data Deduplication**: Prevents duplicate entries using fuzzy matching
- **Scheduled Execution**: Automated crawling with configurable schedules
- **Multiple Output Formats**: JSON, CSV, and database storage options

## Configuration

Edit `config/settings.py` to customize:
- Target sites and URLs
- Crawling frequency
- Rate limiting parameters
- Output formats

## Usage Examples

```python
# Run immediate crawl
python -m scheduler.main --immediate

# Run scheduled crawl
python -m scheduler.main --schedule

# Test specific spider
python -m crawler.spiders.imdb_spider
``` 