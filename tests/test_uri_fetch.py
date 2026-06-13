import requests
import json
import time

url = "https://query.wikidata.org/sparql"
query = """
SELECT ?person ?links WHERE {
  ?person wdt:P31 wd:Q5.
  ?person wikibase:sitelinks ?links.
  FILTER(?links > 40)
}
ORDER BY DESC(?links)
LIMIT 10000
"""

headers = {
    "User-Agent": "wiki-trivia-bot/1.0 (likeyuop@gmail.com)",
    "Accept": "application/sparql-results+json"
}

start = time.time()
print("Running fast URI fetch...")
try:
    response = requests.get(url, params={"query": query}, headers=headers, timeout=60)
    response.raise_for_status()
    bindings = response.json()['results']['bindings']
    print(f"Success: {len(bindings)} rows returned in {time.time()-start:.2f}s")
except Exception as e:
    print("Error:", e)
