import requests

url = "https://query.wikidata.org/sparql"
query = """
SELECT ?person ?links WHERE {
  ?person wdt:P31 wd:Q5.
  ?person wikibase:sitelinks ?links.
}
ORDER BY DESC(?links)
LIMIT 15000
"""

headers = {
    "User-Agent": "wiki-trivia-bot/1.0 (likeyuop@gmail.com)",
    "Accept": "application/sparql-results+json"
}

print("Running Phase 1 query...")
try:
    response = requests.get(url, params={"query": query}, headers=headers, timeout=50)
    response.raise_for_status()
    bindings = response.json()['results']['bindings']
    print("Success:", len(bindings), "rows returned")
except Exception as e:
    print("Error:", e)
