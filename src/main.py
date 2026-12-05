from __future__ import annotations
import asyncio, urllib.parse, requests
from apify import Actor

async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        sub = str(inp.get("subreddit") or "SaaS").strip().lstrip("r/")
        kw = str(inp.get("query") or "alternative").strip()
        url = f"https://www.reddit.com/r/{sub}/search.json?q={urllib.parse.quote(kw)}&restrict_sr=1&sort=new&limit=20"
        r = requests.get(url, headers={"User-Agent": "SmartCalcRedditLeadBot/1.0"}, timeout=15)
        if r.status_code == 200:
            for ch in r.json().get("data", {}).get("children", []):
                d = ch.get("data", {})
                await Actor.push_data({
                    "subreddit": sub,
                    "title": d.get("title", ""),
                    "author": d.get("author", ""),
                    "score": d.get("score", 0),
                    "num_comments": d.get("num_comments", 0),
                    "post_url": "https://www.reddit.com" + d.get("permalink", ""),
                })
        else:
            await Actor.push_data({"subreddit": sub, "http_status": r.status_code, "note": "Rate-limited or unavailable"})

if __name__ == "__main__":
    asyncio.run(main())
