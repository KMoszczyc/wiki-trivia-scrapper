import requests
import json

url = "https://query.wikidata.org/sparql"
query = """
SELECT ?person ?links WHERE {
  ?person wdt:P31 wd:Q5.
  ?person wikibase:sitelinks ?links.
  FILTER(?links > 40)
  ?person wdt:P569 ?dob.
  ?person wdt:P570 ?dod.
  ?person wdt:P19 ?birthPlace.
  ?birthPlace wdt:P17 ?birthCountry.
  ?person wdt:P20 ?deathPlace.
  ?deathPlace wdt:P17 ?deathCountry.
}
ORDER BY DESC(?person)
LIMIT 500
"""

headers = {
    "User-Agent": "wiki-trivia-bot/1.0 (likeyuop@gmail.com)",
    "Accept": "application/sparql-results+json"
}

print("Running strict join query...")
try:
    response = requests.get(url, params={"query": query}, headers=headers, timeout=30)
    response.raise_for_status()
    bindings = response.json()['results']['bindings']
    print("Success:", len(bindings), "rows returned")
except Exception as e:
    print("Error:", e)
