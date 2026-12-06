#!/usr/bin/env python3
"""Click and view counts for a links page, from Cloudflare Workers Analytics Engine.

Usage:
  CF_ACCOUNT_ID=... CF_API_TOKEN=... python3 stats.py [--days 7] [--json]

The token needs the "Account Analytics: Read" permission. Nothing is stored.
Prints: page views by source, top links, and clicks by source for each link.
"""
import argparse, json, os, sys, urllib.request, urllib.error

DATASET = "links_clicks"

def sql(account, token, q):
    req = urllib.request.Request(
        f"https://api.cloudflare.com/client/v4/accounts/{account}/analytics_engine/sql",
        data=q.encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "text/plain"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r).get("data", [])
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:300]
        if e.code in (401, 403):
            sys.exit("Cloudflare refused the token. It needs Account Analytics: Read for this account.\n" + body)
        sys.exit(f"Cloudflare returned {e.code}: {body}")
    except urllib.error.URLError as e:
        sys.exit(f"Couldn't reach api.cloudflare.com ({e.reason}). Run this on your own computer instead.")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    acct, tok = os.environ.get("CF_ACCOUNT_ID"), os.environ.get("CF_API_TOKEN")
    if not acct or not tok:
        sys.exit("Set CF_ACCOUNT_ID and CF_API_TOKEN first.")
    since = f"timestamp > NOW() - INTERVAL '{a.days}' DAY"
    views = sql(acct, tok, f"SELECT blob3 AS src, SUM(_sample_interval) AS n FROM {DATASET} WHERE blob1 = 'view' AND {since} GROUP BY src ORDER BY n DESC FORMAT JSON")
    links = sql(acct, tok, f"SELECT blob2 AS link, SUM(_sample_interval) AS n FROM {DATASET} WHERE blob1 = 'click' AND {since} GROUP BY link ORDER BY n DESC FORMAT JSON")
    by_src = sql(acct, tok, f"SELECT blob2 AS link, blob3 AS src, SUM(_sample_interval) AS n FROM {DATASET} WHERE blob1 = 'click' AND {since} GROUP BY link, src ORDER BY n DESC LIMIT 50 FORMAT JSON")
    if a.json:
        print(json.dumps({"days": a.days, "views": views, "links": links, "bySource": by_src}, indent=2))
        return
    tv = sum(int(r["n"]) for r in views)
    tc = sum(int(r["n"]) for r in links)
    print(f"Last {a.days} days: {tv} page views, {tc} link clicks")
    print("\nPage views by source")
    for r in views:
        print(f"  {r['src'] or '(direct)':<20} {int(r['n'])}")
    print("\nTop links")
    for r in links:
        print(f"  {r['link']:<28} {int(r['n'])}")
    print("\nClicks by source")
    for r in by_src:
        print(f"  {r['link']:<28} {r['src'] or '(direct)':<16} {int(r['n'])}")

if __name__ == "__main__":
    main()
