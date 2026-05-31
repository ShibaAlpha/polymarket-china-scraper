#!/usr/bin/env python3
"""Polymarket China scraper - simpler version"""

import json
import sys
from urllib.request import Request, urlopen
from urllib.error import URLError

API_URL = "https://clob.polymarket.com/markets?active=true&closed=false&limit=1000"

def main():
    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    req = Request(API_URL, headers=headers)
    try:
        with urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode())
    except URLError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    
    markets = data.get("data", [])
    print(f"Total markets: {len(markets)}", file=sys.stderr)
    
    keywords = ["china", "taiwan", "hong kong", "xi jinping"]
    
    results = []
    for m in markets:
        q = m.get("question", "").lower()
        slug = m.get("market_slug", "").lower()
        
        if any(k in q or k in slug for k in keywords):
            tokens = m.get("tokens", [])
            yes_price = no_price = 0
            
            for t in tokens:
                outcome = t.get("outcome", "")
                price = float(t.get("price", 0))
                if "yes" in outcome.lower():
                    yes_price = price
                elif "no" in outcome.lower():
                    no_price = price
            
            volume = m.get("volume", "N/A")
            
            results.append({
                "question": m["question"],
                "slug": m["market_slug"],
                "yes_price": yes_price,
                "no_price": no_price,
                "volume": volume,
                "url": f"https://polymarket.com/event/{m['market_slug']}"
            })
    
    # Sort by yes probability
    results.sort(key=lambda x: x["yes_price"], reverse=True)
    
    print("\n# Polymarket China/Taiwan Markets\n")
    print(f"Found {len(results)} markets:\n")
    
    for r in results[:20]:
        print(f"## {r['question'][:70]}")
        print(f"Yes: {r['yes_price']*100:.0f}% | No: {r['no_price']*100:.0f}% | Vol: {r['volume']}")
        print(f"🔗 {r['url']}")
        print()

if __name__ == "__main__":
    main()