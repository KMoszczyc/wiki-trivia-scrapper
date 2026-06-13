import requests
import json

url = "https://query.wikidata.org/sparql"
query = """
SELECT (COUNT(?person) AS ?count) WHERE {
  ?person wdt:P31 wd:Q5.
  ?person wikibase:sitelinks ?links.
  FILTER(?links > 40)
}
"""

headers = {
    "User-Agent": "wiki-trivia-bot/1.0 (likeyuop@gmail.com)",
    "Accept": "application/sparql-results+json"
}

try:
    response = requests.get(url, params={"query": query}, headers=headers, timeout=30)
    response.raise_for_status()
    print("Count:", response.json()['results']['bindings'][0]['count']['value'])
except Exception as e:
    print("Error:", e)
