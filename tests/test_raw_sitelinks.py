import requests
import time

url = "https://query.wikidata.org/sparql"
query = """
SELECT ?person ?links WHERE {
  ?person wikibase:sitelinks ?links.
  FILTER(?links <= 5000 && ?links > 4500)
}
"""

headers = {
    "User-Agent": "wiki-trivia-bot-v9/1.0 (test@example.com)",
    "Accept": "application/sparql-results+json"
}

start = time.time()
print("Running raw sitelinks range query...")
try:
    response = requests.get(url, params={"query": query}, headers=headers, timeout=60)
    response.raise_for_status()
    bindings = response.json()['results']['bindings']
    print(f"Success: {len(bindings)} rows in {time.time()-start:.2f}s")
except Exception as e:
    print("Error:", e)
