import time
import requests
import re
from typing import List, Dict, Any

HEADERS = {"User-Agent": "wiki-trivia-bot-v14/1.0 (trivia-miner@example.com)"}

def fetch_wiki_titles(items: List[Dict[str, Any]], lang: str = "en") -> List[str]:
    """Resolve Wikidata Q-IDs to Wikipedia article titles in batches."""
    qid_to_idx = {}
    for i, item in enumerate(items):
        qid = item["uri"].split("/")[-1]
        qid_to_idx[qid] = i

    qids = list(qid_to_idx.keys())
    titles = [None] * len(items)
    sitefilter = f"{lang}wiki"

    for i in range(0, len(qids), 50):
        batch = qids[i:i + 50]
        params = {
            "action": "wbgetentities",
            "ids": "|".join(batch),
            "props": "sitelinks",
            "sitefilter": sitefilter,
            "format": "json",
        }
        for attempt in range(5):
            try:
                resp = requests.get("https://www.wikidata.org/w/api.php", params=params, headers=HEADERS, timeout=30)
                resp.raise_for_status()
                data = resp.json()
                for qid, entity in data.get("entities", {}).items():
                    title = entity.get("sitelinks", {}).get(sitefilter, {}).get("title")
                    if title and qid in qid_to_idx:
                        titles[qid_to_idx[qid]] = title
                break
            except Exception as e:
                print(f"[Wiki titles batch {i}] Error (attempt {attempt+1}/5): {e}")
                time.sleep(10)
        time.sleep(1)

    return titles

def _fetch_description_batch(batch: List[str], title_to_indices: Dict[str, List[int]], descriptions: List[str], lang: str):
    params = {
        "action": "query",
        "format": "json",
        "titles": "|".join(batch),
        "prop": "extracts",
        "exintro": True,
        "explaintext": True,
        "redirects": 1,
    }
    url = f"https://{lang}.wikipedia.org/w/api.php"
    for attempt in range(5):
        try:
            resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            
            normalized = {n["from"]: n["to"] for n in data.get("query", {}).get("normalized", [])}
            redirects = {r["from"]: r["to"] for r in data.get("query", {}).get("redirects", [])}
            
            pages = data.get("query", {}).get("pages", {})
            title_to_extract = {}
            for page in pages.values():
                if "missing" not in page:
                    extract = page.get("extract", "").strip()
                    if extract:
                        extract = re.sub(r'/[^/]+/(?:\s+[-A-Z0-9a-z]+)?', '', extract)
                        extract = re.sub(r'[A-Za-z]+:\s*[^\[]*?\[[^\]]+\]', '', extract)
                        extract = re.sub(r'\(\s*[;,]\s*', '(', extract)
                        extract = re.sub(r'\s*;\s*;\s*', '; ', extract)
                        extract = re.sub(r'\(\s+', '(', extract)
                        extract = re.sub(r'\s+\)', ')', extract)
                        extract = re.sub(r'\(\s*;\s*', '(', extract)
                        extract = re.sub(r'\s+', ' ', extract).strip()
                        title_to_extract[page["title"]] = extract

            for original_title in batch:
                resolved_title = normalized.get(original_title, original_title)
                resolved_title = redirects.get(resolved_title, resolved_title)
                
                if resolved_title in title_to_extract:
                    extract = title_to_extract[resolved_title]
                    for idx in title_to_indices.get(original_title, []):
                        descriptions[idx] = extract
            break
        except Exception as e:
            print(f"[Descriptions batch error] Error (attempt {attempt+1}/5): {e}")
            time.sleep(10)

def fetch_descriptions(items: List[Dict[str, Any]], lang: str = "en") -> None:
    """Fetch short Wikipedia descriptions for each item in place."""
    print(f"\n--- Fetching {lang} Wikipedia descriptions ---")
    
    print("Resolving Wikidata IDs to Wikipedia titles...")
    titles = fetch_wiki_titles(items, lang)
    resolved = sum(1 for t in titles if t)
    print(f"Resolved {resolved}/{len(items)} Wikipedia titles.")

    for i, item in enumerate(items):
        if titles[i]:
            item["_wiki_title"] = titles[i]

    descriptions = [None] * len(items)
    title_to_indices = {}
    for i, t in enumerate(titles):
        if t:
            title_to_indices.setdefault(t, []).append(i)

    title_list = list(title_to_indices.keys())
    for i in range(0, len(title_list), 20):
        batch = title_list[i:i + 20]
        _fetch_description_batch(batch, title_to_indices, descriptions, lang)
        print(f"   Fetched descriptions {min(i + 20, len(title_list))}/{len(title_list)}")
        time.sleep(2)

    for i, desc in enumerate(descriptions):
        if desc:
            items[i]["description"] = desc

    filled = sum(1 for d in descriptions if d)
    print(f"Descriptions fetch complete: {filled}/{len(items)} populated.")

def fetch_total_pageviews(items: List[Dict[str, Any]], lang: str = "en") -> None:
    """Fetch total Wikipedia pageviews since 2015 using the Wikimedia REST API (async)."""
    print(f"\n--- Fetching total Wikipedia pageviews ({lang}) ---")
    import asyncio
    import aiohttp
    import urllib.parse
    
    async def fetch_pv(session, item, semaphore):
        title_str = item.get("_wiki_title") or item.get("name_en")
        if not title_str:
            item["pageviews"] = 0
            return
            
        title = urllib.parse.quote(title_str.replace(" ", "_"), safe="")
        url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{lang}.wikipedia.org/all-access/all-agents/{title}/monthly/2015070100/2030010100"
        
        async with semaphore:
            for attempt in range(10):
                try:
                    async with session.get(url, timeout=10) as r:
                        if r.status == 200:
                            data = await r.json()
                            item["pageviews"] = sum(month.get("views", 0) for month in data.get("items", []))
                            return
                        elif r.status == 404:
                            item["pageviews"] = 0
                            return
                        elif r.status == 429:
                            await asyncio.sleep(2 + attempt) # Exponential backoff
                            continue
                        await asyncio.sleep(1)
                except Exception:
                    await asyncio.sleep(2 + attempt)
            item["pageviews"] = 0

    async def run_fetch():
        semaphore = asyncio.Semaphore(5)
        async with aiohttp.ClientSession(headers=HEADERS) as session:
            tasks = [asyncio.create_task(fetch_pv(session, item, semaphore)) for item in items]
            
            done = 0
            for coro in asyncio.as_completed(tasks):
                await coro
                done += 1
                if done % 100 == 0:
                    print(f"   Fetched pageviews {done}/{len(items)}")

    asyncio.run(run_fetch())
    print(f"Total pageviews fetch complete.")
