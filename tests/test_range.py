import requests
import json

url = "https://query.wikidata.org/sparql"
query = """
SELECT ?person ?personLabel ?dob ?dod ?birthPlaceLabel ?deathPlaceLabel ?citizenshipLabel ?links ?birthCountryLabel ?deathCountryLabel WHERE {
  {
    SELECT ?person ?links ?dod WHERE {
      ?person wdt:P31 wd:Q5.
      ?person wikibase:sitelinks ?links.
      FILTER(?links >= 150 && ?links < 200)
      OPTIONAL { ?person wdt:P570 ?dod. }
      FILTER(BOUND(?dod))
    }
  }
  OPTIONAL { ?person wdt:P569 ?dob. }
  OPTIONAL { 
    ?person wdt:P19 ?birthPlace. 
    OPTIONAL { ?birthPlace wdt:P17 ?birthCountry. }
  }
  OPTIONAL { 
    ?person wdt:P20 ?deathPlace. 
    OPTIONAL { ?deathPlace wdt:P17 ?deathCountry. }
  }
  OPTIONAL { ?person wdt:P27 ?citizenship. }

  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
"""

headers = {
    "User-Agent": "wiki-trivia-bot/1.0 (likeyuop@gmail.com)",
    "Accept": "application/sparql-results+json"
}

print("Running range query...")
try:
    response = requests.get(url, params={"query": query}, headers=headers, timeout=30)
    response.raise_for_status()
    bindings = response.json()['results']['bindings']
    print("Success:", len(bindings), "rows returned")
except Exception as e:
    print("Error:", e)
