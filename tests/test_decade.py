import requests
import time

url = "https://query.wikidata.org/sparql"
query = """
SELECT ?person ?personLabel ?dob ?dod ?birthPlaceLabel ?deathPlaceLabel ?citizenshipLabel ?links ?birthCountryLabel ?deathCountryLabel WHERE {
  ?person wdt:P31 wd:Q5.
  ?person wdt:P569 ?dob.
  FILTER(?dob >= "1850-01-01"^^xsd:dateTime && ?dob < "1860-01-01"^^xsd:dateTime)
  ?person wikibase:sitelinks ?links.
  FILTER(?links > 40)
  
  OPTIONAL { ?person wdt:P570 ?dod. }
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
    "User-Agent": "wiki-trivia-bot-v10/1.0 (test@example.com)",
    "Accept": "application/sparql-results+json"
}

start = time.time()
print("Running decade query with all properties...")
try:
    response = requests.get(url, params={"query": query}, headers=headers, timeout=60)
    response.raise_for_status()
    bindings = response.json()['results']['bindings']
    print(f"Success: {len(bindings)} rows in {time.time()-start:.2f}s")
except Exception as e:
    print("Error:", e)
