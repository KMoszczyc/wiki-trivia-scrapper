import requests
import time

url = "https://query.wikidata.org/sparql"
query_template = """
SELECT ?person ?links WHERE {{
  ?person wdt:P31 wd:Q5.
  ?person wikibase:sitelinks ?links.
  FILTER(?links > 40)
  ?person wdt:P570 ?dod.
}}
OFFSET {offset}
LIMIT 500
"""

headers = {
    "User-Agent": "wiki-trivia-bot-v5/1.0 (test@example.com)",
    "Accept": "application/sparql-results+json"
}

print("Testing offset for flat query...")
for offset in [0, 500, 5000]:
    try:
        q = query_template.format(offset=offset)
        start = time.time()
        response = requests.get(url, params={"query": q}, headers=headers, timeout=60)
        response.raise_for_status()
        bindings = response.json()['results']['bindings']
        print(f"OFFSET {offset} - Success: {len(bindings)} rows in {time.time()-start:.2f}s")
    except Exception as e:
        print(f"OFFSET {offset} - Error: {e}")
