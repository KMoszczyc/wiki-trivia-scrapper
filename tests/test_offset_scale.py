import requests
import time

url = "https://query.wikidata.org/sparql"
query_template = """
SELECT ?person ?links WHERE {{
  ?person wdt:P31 wd:Q5.
  ?person wikibase:sitelinks ?links.
  FILTER(?links > 40)
}}
ORDER BY DESC(?links)
OFFSET {offset}
LIMIT 500
"""

headers = {
    "User-Agent": "wiki-trivia-bot/1.0 (likeyuop@gmail.com)",
    "Accept": "application/sparql-results+json"
}

print("Testing top-N sort offsets...")
for offset in [0, 500, 1000, 5000, 9500]:
    try:
        q = query_template.format(offset=offset)
        start = time.time()
        response = requests.get(url, params={"query": q}, headers=headers, timeout=30)
        response.raise_for_status()
        bindings = response.json()['results']['bindings']
        print(f"OFFSET {offset} - Success: {len(bindings)} rows in {time.time()-start:.2f}s. First link count: {bindings[0]['links']['value']}")
    except Exception as e:
        print(f"OFFSET {offset} - Error:", e)
