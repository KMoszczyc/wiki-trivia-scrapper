from src.core.sparql import run_query
query = '''
SELECT ?person ?personLabel ?statements ?sitelinks WHERE {
  VALUES ?person { wd:Q36451 wd:Q43361 wd:Q2831 wd:Q762 }
  ?person wikibase:statements ?statements .
  ?person wikibase:sitelinks ?sitelinks .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "[AUTO_LANGUAGE],en". }
}
'''
print(run_query(query))
