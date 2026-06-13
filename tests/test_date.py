import requests
import time

url = "https://query.wikidata.org/sparql"
query = """
SELECT ?person ?links WHERE {
  ?person wdt:P31 wd:Q5.
  ?person wdt:P569 ?dob.
  FILTER(?dob >= "1800-01-01"^^xsd:dateTime && ?dob < "1900-01-01"^^xsd:dateTime)
  ?person wikibase:sitelinks ?links.
  FILTER(?links > 40)
}
"""

headers = {
    "User-Agent": "wiki-trivia-bot-v8/1.0 (test@example.com)",
    "Accept": "application/sparql-results+json"
}

start = time.time()
print("Running date range query (19th century)...")
try:
    response = requests.get(url, params={"query": query}, headers=headers, timeout=60)
    response.raise_for_status()
    bindings = response.json()['results']['bindings']
    print(f"Success: {len(bindings)} rows in {time.time()-start:.2f}s")
except Exception as e:
    print("Error:", e)
