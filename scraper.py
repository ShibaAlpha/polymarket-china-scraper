#!/usr/bin/env python3
"""
Polymarket Scraper - Fetch China/Taiwan related markets
Uses browser automation or direct API

Note: Direct API calls may be blocked by Polymarket (403 Forbidden).
This scanner uses BeautifulSoup to parse the main prediction pages.

Author: Kai @ OpenClaw
License: MIT
"""

import argparse
import json
import re
import sys
from datetime import datetime
from urllib.request import Request, urlopen
from urllib.error import URLError
from urllib.parse import quote

# Base URL for Polymarket
MARKETS_URL = "https://polymarket.com/predictions/{category}"
EVENT_URL = "https://polymarket.com/event/{slug}"

# Category mappings
CATEGORIES = {
    "china": "china",
    "taiwan": "taiwan", 
    "hongkong": "hong-kong",
    "iran": "iran",
    "all": "",
}


def fetch_page(category: str = "china") -> str:
    """Fetch HTML from Polymarket"""
    url = MARKETS_URL.format(category=category)
    if not url.endswith("china"):
        url = "https://polymarket.com/markets"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    
    try:
        req = Request(url, headers=headers)
        with urlopen(req, timeout=30) as response:
            return response.read().decode()
    except URLError as e:
        print(f"Error fetching {url}: {e}", file=sys.stderr)
        return ""


def extract_markets_from_html(html: str) -> list:
    """Extract market data from HTML (simple regex-based parser)"""
    markets = []
    
    # Pattern to find market slugs and questions
    # Looking for data attributes in the HTML
    market_pattern = r'data-(?:slug|question|volume|prob)="([^"]*)"'
    
    # Alternative: look for links to /event/slug
    event_links = re.findall(r'href="/event/([^"]+)"', html)
    
    # Get unique event slugs
    unique_slugs = list(set(event_links))
    
    for slug in unique_slugs:
        slug_clean = slug.replace('-', ' ').title()
        
        # Try to determine if China-related
        keywords = ['china', 'taiwan', 'hong kong', 'xi jinping', 'invade', 'taiwan']
        is_relevant = any(k in slug.lower() for k in keywords)
        
        if is_relevant:
            markets.append({
                "slug": slug,
                "question": slug_clean,
                "url": f"https://polymarket.com/event/{slug}"
            })
    
    return markets


def get_market_prices(slug: str) -> dict:
    """Try to get price data for a specific market"""
    html = fetch_page(slug)
    if not html:
        return {}
    
    # Try to extract yes/no prices
    # Pattern: looking for cents prices like "7¢" or "16¢"
    yes_match = re.search(r'(\d+)%?\s*(?:Yes|yes|y(?:es)?)[^\d]*(\d+)', html, re.IGNORECASE)
    
    prices = {}
    if yes_match:
        prices["yes"] = int(yes_match.group(1)) / 100
    
    return prices


def format_output(markets: list, format: str = "json") -> str:
    """Format markets for output"""
    if format == "json":
        return json.dumps(markets, indent=2, ensure_ascii=False)
    
    elif format == "md":
        lines = ["# Polymarket China/Taiwan Markets", "", f"Updated: {datetime.now().isoformat()}", ""]
        lines.append("| Market | Yes % | Volume | Ends |")
        lines.append("|-------|------|--------|------|")
        
        for m in markets:
            q = m.get("question", "")[:50]
            yes = m.get("probability", "N/A")
            vol = m.get("volume", "$0")
            end = m.get("end_date", "TBD")
            lines.append(f"| {q} | {yes} | {vol} | {end} |")
        
        return "\n".join(lines)
    
    elif format == "csv":
        lines = ["question,probability,volume,end_date,url"]
        for m in markets:
            q = m.get("question", "").replace(",", ";")
            p = m.get("probability", "")
            v = m.get("volume", "")
            e = m.get("end_date", "")
            u = m.get("url", "")
            lines.append(f'"{q}",{p},"{v}","{e}","{u}"')
        return "\n".join(lines)
    
    return str(markets)


def main():
    parser = argparse.ArgumentParser(description="Polymarket China scraper")
    parser.add_argument("-o", "--output", help="Output file")
    parser.add_argument("-f", "--format", choices=["json", "md", "csv"], default="json",
                      help="Output format")
    parser.add_argument("-c", "--category", default="china",
                      help="Category: china, taiwan, hongkong, all")
    parser.add_argument("-l", "--limit", type=int, default=50,
                      help="Max markets to fetch")
    parser.add_argument("-v", "--min-volume", type=int, default=0,
                      help="Minimum volume in USD")
    args = parser.parse_args()
    
    categories = CATEGORIES.keys() if args.category == "all" else [args.category]
    
    all_markets = []
    
    for cat in categories:
        html = fetch_page(cat)
        markets = extract_markets_from_html(html)
        all_markets.extend(markets)
    
    # Deduplicate
    seen = set()
    unique = []
    for m in all_markets:
        if m["slug"] not in seen:
            seen.add(m["slug"])
            unique.append(m)
    
    # Limit
    unique = unique[:args.limit]
    
    output = format_output(unique, args.format)
    
    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
        print(f"Wrote {len(unique)} markets to {args.output}")
    else:
        print(output)


if __name__ == "__main__":
    main()