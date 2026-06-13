import requests

url = "https://query.wikidata.org/sparql"
query = """
SELECT ?person ?personLabel ?dob ?dod ?birthPlaceLabel ?deathPlaceLabel ?citizenshipLabel ?links WHERE {
  {
    SELECT ?person ?links WHERE {
      ?person wdt:P31 wd:Q5.
      ?person wikibase:sitelinks ?links.
      FILTER(?links > 150)
    }
    LIMIT 200
  }
  OPTIONAL { ?person wdt:P569 ?dob. }
  OPTIONAL { ?person wdt:P570 ?dod. }
  OPTIONAL { ?person wdt:P19 ?birthPlace. }
  OPTIONAL { ?person wdt:P20 ?deathPlace. }
  OPTIONAL { ?person wdt:P27 ?citizenship. }
  
  FILTER(BOUND(?dod))

  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
ORDER BY DESC(?links)
LIMIT 10
"""

headers = {
    "User-Agent": "wiki-trivia-bot/1.0 (likeyuop@gmail.com)",
    "Accept": "application/sparql-results+json"
}

print("Running query...")
try:
    response = requests.get(url, params={"query": query}, headers=headers, timeout=30)
    response.raise_for_status()
    print("Success:", len(response.json()['results']['bindings']), "results")
except Exception as e:
    print("Error:", e)
