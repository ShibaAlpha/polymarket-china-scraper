# Polymarket China Scraper

Scraper for fetching China/Taiwan/Hong Kong related prediction markets from Polymarket.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

Scrape Polymarket prediction markets related to China, Taiwan, Hong Kong, and Asia-Pacific geopolitics.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Scrape all China-related markets to JSON
python scraper.py --output china_markets.json

# Scrape to Markdown table
python scraper.py --output china_markets.md --format md

# Scrape specific category
python scraper.py --category taiwan --output taiwan.json
```

## Options

- `--output`, `-o`: Output file (default: stdout)
- `--format`, `-f`: Output format: json, md, csv (default: json)
- `--category`: Filter by category: china, taiwan, hongkong, all (default: all)
- `--limit`, `-l`: Number of markets to fetch (default: 50)
- `--min-volume`, `-v`: Minimum volume threshold in USD (default: 0)

## Example Output

```json
[
  {
    "question": "Will China invade Taiwan by end of 2026?",
    "yes_probability": 0.07,
    "volume_usd": 31000000,
    "end_date": "2026-12-31",
    "url": "https://polymarket.com/event/will-china-invade-taiwan-before-2027",
    "category": "china,taiwan"
  }
]
```

## Features

- Fetches live market data from Polymarket CLOB API
- Filters for China/Taiwan/Hong Kong related markets
- Outputs to JSON, Markdown, or CSV
- Command-line interface with arguments

## License

MIT