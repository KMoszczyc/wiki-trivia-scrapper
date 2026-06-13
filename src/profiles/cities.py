from typing import List, Dict, Any
from src.profiles.base import ExtractorProfile

class CitiesProfile(ExtractorProfile):
    @property
    def name(self) -> str:
        return "cities"

    def get_date_intervals(self) -> List[str]:
        # Cities don't have DOB. We could filter by population or inception date.
        # For simplicity, we just return a single interval that grabs the top cities by sitelinks.
        return [""] 

    def get_phase1_query(self, date_filter: str) -> str:
        # Q515 is "city"
        return f"""
        SELECT ?city ?links WHERE {{
          ?city wdt:P31 wd:Q515.
          ?city wikibase:sitelinks ?links.
          FILTER(?links > 100)
        }}
        """

    def get_phase2_query(self, uris_str: str) -> str:
        return f"""
        SELECT ?city ?cityLabel ?countryLabel ?population ?inception ?links WHERE {{
          VALUES ?city {{ {uris_str} }}
          
          ?city wikibase:sitelinks ?links.
          OPTIONAL {{ ?city wdt:P17 ?country. }}
          OPTIONAL {{ ?city wdt:P1082 ?population. }}
          OPTIONAL {{ ?city wdt:P571 ?inception. }}
          
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        """

    def parse_results(self, bindings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        cities_map = {}
        
        for item in bindings:
            uri = item.get("city", {}).get("value")
            if not uri:
                continue
                
            if uri not in cities_map:
                cities_map[uri] = {
                    "uri": uri,
                    "name": item.get("cityLabel", {}).get("value"),
                    "country": item.get("countryLabel", {}).get("value"),
                    "population": item.get("population", {}).get("value"),
                    "inception": item.get("inception", {}).get("value"),
                    "links": int(item.get("links", {}).get("value", 0)) if "links" in item else 0,
                }
                
        return list(cities_map.values())

    def calculate_hpi(self, item: Dict[str, Any]) -> float:
        """Simple HPI for cities based on pageviews and links."""
        links = item.get('links', 0)
        pageviews = max(item.get('pageviews', 1), 1)
        return float((links ** 3) * (pageviews ** 0.5))
