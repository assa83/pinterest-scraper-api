"""Pinterest pins for a keyword, a board or a profile, saved to a CSV.

Usage:
  python example.py "boho bedroom"
  python example.py "vegan recipes" "meal prep" --max 200
  python example.py --url https://www.pinterest.com/homesgardensofficial/kitchen-ideas/
  python example.py "makeup tutorial" --type videos
"""
import argparse
import csv
import os
import sys

from apify_client import ApifyClient

ACTOR = "lagenuina_agency/pinterest-scraper"
COLUMNS = ["type", "rank", "title", "description", "link", "domain", "saves", "reactions", "isVideo", "videoUrl",
           "productName", "productPrice", "productCurrency", "createdAt", "pinnerUsername", "boardName", "boardUrl",
           "imageUrl", "url", "pinId", "searchQuery", "sourceUrl", "error"]


def rows(items):
    """Dataset items -> CSV rows, header first. Board and profile rows keep their name in `title`."""
    out = [COLUMNS]
    for it in items:
        row = {**it, "title": it.get("title") or it.get("name"), "error": it.get("error", "")}
        out.append([row.get(c) for c in COLUMNS])
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("keywords", nargs="*", help='search keywords: "boho bedroom"')
    p.add_argument("--url", action="append", default=[], help="Pinterest board, section, profile, pin or search URL (repeatable)")
    p.add_argument("--type", default="pins", choices=["pins", "videos", "boards", "profiles"], help="what keyword searches return")
    p.add_argument("--max", type=int, default=50, help="max pins per keyword or URL")
    p.add_argument("--out", default="pinterest.csv", help="output CSV")
    a = p.parse_args()
    if not a.keywords and not a.url:
        p.error("give at least one keyword or --url")

    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first: https://console.apify.com/settings/integrations")

    client = ApifyClient(token)
    run = client.actor(ACTOR).call(run_input={
        "searchQueries": a.keywords, "startUrls": a.url, "searchType": a.type, "maxPins": a.max,
    })
    items = client.dataset(run["defaultDatasetId"]).list_items().items

    with open(a.out, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows(items))
    for it in items:
        if it.get("error"):
            print(f"{it.get('input')}: {it['error']} - {it.get('message')}", file=sys.stderr)
    ok = sum(1 for it in items if not it.get("error"))
    print(f"{ok} row(s) -> {a.out}")


if __name__ == "__main__":
    main()
