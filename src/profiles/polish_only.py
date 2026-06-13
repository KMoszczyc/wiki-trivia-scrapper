from typing import List, Dict, Any
from src.profiles.people import PeopleProfile

class PolishOnlyProfile(PeopleProfile):
    @property
    def name(self) -> str:
        return "polish_only"

    @property
    def wiki_language(self) -> str:
        return "pl"

    def get_phase1_query(self, date_filter: str) -> str:
        return f"""
        SELECT ?person ?links WHERE {{
          ?person wdt:P31 wd:Q5.
          ?person wdt:P570 ?dod.
          {date_filter}
          ?person wikibase:sitelinks ?links.
          FILTER(?links > 5)
          
          # Strict geographical and genealogical filters
          {{
            ?person wdt:P27 wd:Q36 . # Poland
          }} UNION {{
            ?person wdt:P27 wd:Q172107 . # Polish-Lithuanian Commonwealth
          }} UNION {{
            ?person wdt:P27 wd:Q207272 . # Second Polish Republic
          }} UNION {{
            ?person wdt:P27 wd:Q199467 . # Kingdom of Poland
          }} UNION {{
            ?person wdt:P27 wd:Q212629 . # Polish People's Republic
          }} UNION {{
            ?person wdt:P27 wd:Q104863335 . # Civitas Schinesghe (early Poland)
          }} UNION {{
            ?person wdt:P1412 wd:Q809 . # Speaks Polish
          }}
          
          ?sitelink schema:about ?person ;
                    schema:isPartOf <https://pl.wikipedia.org/> .
        }}
        """

    def calculate_hpi(self, item: Dict[str, Any]) -> float:
        links = item.get('links', 0)
        pageviews = max(item.get('pageviews', 1), 1)
        base_hpi = float((links ** 2) * (pageviews ** 0.5))
        
        # Domain Multiplier: Boost Politicians, Military, Scientists
        category = item.get("category", "Other")
        domain_multiplier = 1.0
        if category in ["Science & Math", "Religion & Philosophy", "Medicine", "Exploration & Travel"]:
            domain_multiplier = 3.0
        elif category in ["Politics & Law", "Military", "Business & Economics"]:
            domain_multiplier = 3.0
        elif category in ["Arts & Literature"]:
            domain_multiplier = 1.0
        elif category in ["Music", "Film & Theater", "Sports"]:
            domain_multiplier = 0.2
            
        base_hpi *= domain_multiplier
        
        # Era Multiplier: Heavily boost ancient figures (like Mieszko I)
        era_multiplier = 1.0
        dob_str = str(item.get('dob', ''))
        if dob_str and dob_str != 'None':
            is_bce = dob_str.startswith('-')
            year_str = dob_str[1:].split('-')[0] if is_bce else dob_str.split('-')[0]
            try:
                year = int(year_str)
                if is_bce:
                    year = -year
                
                if year < 1000:
                    era_multiplier = 10.0
                elif year < 1500:
                    era_multiplier = 8.0
                elif year < 1800:
                    era_multiplier = 5.0
                elif year < 1900:
                    era_multiplier = 3.0
            except ValueError:
                pass
                
        base_hpi *= era_multiplier
        
        return float(base_hpi)

    def parse_results(self, bindings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        # Override to relax the strict birthPlace/deathPlace requirements for ancient kings
        people_map = {}
        from src.profiles.people import parse_coords, CATEGORY_MAP

        for item in bindings:
            uri = item.get("person", {}).get("value")
            if not uri:
                continue
                
            # We only strictly require DOB
            if not item.get("dob", {}).get("value"):
                continue
            
            birth_lat, birth_lon = parse_coords(item.get("birthCoords", {}).get("value"))
            death_lat, death_lon = parse_coords(item.get("deathCoords", {}).get("value"))
                
            if uri not in people_map:
                people_map[uri] = {
                    "uri": uri,
                    "name_en": item.get("personLabel", {}).get("value"),
                    "name_pl": item.get("namePl", {}).get("value", item.get("personLabel", {}).get("value")),
                    "dob": item.get("dob", {}).get("value"),
                    "dod": item.get("dod", {}).get("value"),
                    "birth_place": item.get("birthPlaceLabel", {}).get("value"),
                    "birth_country": item.get("birthCountryLabel", {}).get("value"),
                    "birth_lat": birth_lat,
                    "birth_lon": birth_lon,
                    "death_place": item.get("deathPlaceLabel", {}).get("value"),
                    "death_country": item.get("deathCountryLabel", {}).get("value"),
                    "death_lat": death_lat,
                    "death_lon": death_lon,
                    "links": int(item.get("links", {}).get("value", 0)),
                    "citizenship": item.get("citizenshipLabel", {}).get("value"),
                    "occupation": item.get("occupationLabel", {}).get("value"),
                    "category": "Other",
                    "description": "",
                    "pageviews": 0,
                    "hpi": 0.0
                }
            else:
                existing = people_map[uri]
                if item.get("citizenshipLabel", {}).get("value"):
                    c_new = item["citizenshipLabel"]["value"]
                    if existing["citizenship"] and c_new not in existing["citizenship"]:
                        existing["citizenship"] += f", {c_new}"
                    elif not existing["citizenship"]:
                        existing["citizenship"] = c_new
                        
                if item.get("occupationLabel", {}).get("value"):
                    o_new = item["occupationLabel"]["value"]
                    if existing["occupation"] and o_new not in existing["occupation"]:
                        existing["occupation"] += f", {o_new}"
                    elif not existing["occupation"]:
                        existing["occupation"] = o_new

        for person in people_map.values():
            occupations = str(person["occupation"]).lower()
            
            assigned_category = "Other"
            highest_multiplier = -1.0
            
            # Domain multiplier evaluation logic to find the highest matching category
            multiplier_tiers = {
                "Science & Math": 3.0,
                "Religion & Philosophy": 3.0,
                "Politics & Law": 3.0,
                "Arts & Literature": 1.0,
                "Music": 0.2,
                "Film & Theater": 0.2,
                "Sports": 0.2
            }
            
            for cat, keywords in CATEGORY_MAP.items():
                if any(kw in occupations for kw in keywords):
                    tier = multiplier_tiers.get(cat, 1.0)
                    if tier > highest_multiplier:
                        highest_multiplier = tier
                        assigned_category = cat
                        
            person["category"] = assigned_category

        return list(people_map.values())
