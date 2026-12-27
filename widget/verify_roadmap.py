"""Checks every problem in widget.js against the sites' own data.

- Codeforces: the public API (problemset.problems): the problem exists, and its name and rating match.
- LeetCode: the public GraphQL endpoint: the slug exists, the title and difficulty match, and it is free.

Run: python3 widget/verify_roadmap.py   (needs network; standard library only)
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

UA = {"User-Agent": "cp-scribe-roadmap-check", "Content-Type": "application/json"}


def rows():
    src = (Path(__file__).parent / "widget.js").read_text()
    block = src[src.index("const ROAD = [") + 13: src.index("];", src.index("const ROAD = ["))]
    return [json.loads(m) for m in re.findall(r'\["(?:lc|cf)".*?\]', block)]


def get(url, data=None):
    req = urllib.request.Request(url, data, UA)
    return json.load(urllib.request.urlopen(req, timeout=60))


def main():
    road = rows()
    cf = {f"{p['contestId']}/{p['index']}": p for p in get("https://codeforces.com/api/problemset.problems")["result"]["problems"]}
    bad, seen = 0, set()
    for site, key, title, level, topic in road:
        why = None
        if (site, key) in seen:
            why = "listed twice"
        seen.add((site, key))
        if site == "cf":
            p = cf.get(key)
            if not p:
                why = "no such Codeforces problem"
            elif p["name"] != title or p.get("rating") != level:
                why = f"site says {p['name']!r}, rating {p.get('rating')}"
        else:
            q = json.dumps({"query": "query($s:String!){question(titleSlug:$s){title difficulty isPaidOnly}}", "variables": {"s": key}}).encode()
            d = get("https://leetcode.com/graphql", q)["data"]["question"]
            time.sleep(0.3)  # be gentle with the site
            if not d:
                why = "no such LeetCode problem"
            elif d["isPaidOnly"]:
                why = "LeetCode Premium only"
            elif d["title"] != title or d["difficulty"] != level:
                why = f"site says {d['title']!r}, {d['difficulty']}"
        if why:
            bad += 1
            print(f"BAD {site}:{key}  {why}")
    print(f"{len(road)} problems checked, {bad} bad")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
