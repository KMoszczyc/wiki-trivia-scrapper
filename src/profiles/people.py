from typing import List, Dict, Any
import pandas as pd
from src.profiles.base import ExtractorProfile
from src.core.geocoding import fill_missing_coordinates

CATEGORY_MAP = {
    "Politics & Law": [
        "politician", "monarch", "president", "diplomat", "lawyer", "judge",
        "prime minister", "head of state", "head of government", "statesperson",
        "governor", "senator", "viceroy", "sultan", "emperor", "empress",
        "king", "queen", "pharaoh", "chancellor", "mayor", "minister",
        "revolutionary", "political activist", "civil rights advocate",
        "legislator", "jurist", "chief justice", "dictator", "tyrant",
    ],
    "Science & Math": [
        "physicist", "chemist", "mathematician", "biologist", "astronomer",
        "scientist", "inventor", "engineer", "naturalist", "geologist",
        "botanist", "zoologist", "geneticist", "neuroscientist",
        "computer scientist", "paleontologist", "archaeologist",
        "pharmacologist", "epidemiologist", "biochemist",
    ],
    "Arts & Literature": [
        "writer", "poet", "painter", "sculptor", "novelist", "author",
        "dramatist", "essayist", "journalist", "illustrator", "cartoonist",
        "photographer", "architect", "art critic", "literary critic",
        "comics artist", "lyricist", "librettist", "short story writer",
        "printmaker", "calligrapher", "ceramicist",
    ],
    "Music": [
        "singer", "musician", "guitarist", "pianist", "rapper", "composer",
        "conductor", "songwriter", "singer-songwriter", "drummer",
        "violinist", "cellist", "opera singer", "disc jockey", "bassist",
        "record producer", "bandleader",
    ],
    "Film & Theater": [
        "actor", "film director", "screenwriter", "playwright",
        "film producer", "television presenter", "voice actor",
        "stage actor", "comedian", "film actor", "television actor",
        "cinematographer", "animator", "choreographer",
    ],
    "Sports": [
        "association football player", "cricketer", "tennis player",
        "boxer", "athlete", "swimmer", "racing driver", "cyclist",
        "basketball player", "baseball player", "ice hockey player",
        "rugby union player", "golfer", "chess player", "wrestler",
        "martial artist", "gymnast", "ski jumper", "sprinter",
        "sport shooter", "fencer",
    ],
    "Religion & Philosophy": [
        "philosopher", "theologian", "pope", "priest", "rabbi",
        "religious leader", "bishop", "cardinal", "imam", "monk",
        "missionary", "saint", "mystic", "preacher", "nun",
        "cleric", "mufti",
    ],
    "Military": [
        "military officer", "general", "admiral", "soldier",
        "military leader", "military personnel", "field marshal",
        "naval officer", "air force officer", "war hero", "mercenary",
        "knight", "samurai", "warlord", "partisan",
    ],
    "Business & Economics": [
        "businessperson", "economist", "entrepreneur", "banker",
        "industrialist", "merchant", "financier", "philanthropist",
        "trade unionist",
    ],
    "Medicine": [
        "physician", "surgeon", "psychiatrist", "nurse",
        "psychologist", "neurosurgeon", "pathologist", "dentist",
        "medical researcher", "epidemiologist", "pharmacist",
    ],
    "Exploration & Travel": [
        "explorer", "navigator", "astronaut", "mountaineer",
        "cartographer", "cosmonaut", "aviator", "pilot",
    ],
}

_OCCUPATION_TO_CATEGORY = {}
for _cat, _occupations in CATEGORY_MAP.items():
    for _occ in _occupations:
        _OCCUPATION_TO_CATEGORY[_occ] = _cat

def get_category(occupations: List[str]) -> str:
    # Check occupations against categories in priority order (highest multiplier first)
    priority_order = [
        "Science & Math", 
        "Religion & Philosophy", 
        "Medicine", 
        "Exploration & Travel",
        "Politics & Law", 
        "Military", 
        "Business & Economics",
        "Arts & Literature",
        "Music", 
        "Film & Theater", 
        "Sports"
    ]
    
    # Create a reverse mapping of occupations available for this person
    person_categories = set()
    for occ in occupations:
        cat = _OCCUPATION_TO_CATEGORY.get(occ.lower())
        if cat:
            person_categories.add(cat)
            
    # Return the highest priority category they belong to
    for priority_cat in priority_order:
        if priority_cat in person_categories:
            return priority_cat
            
    return "Other"

def parse_coords(coord_str: str):
    """Parse 'Point(lon lat)' into lat, lon."""
    if not coord_str:
        return None, None
    import re
    m = re.match(r"Point\(([-\d\.]+) ([-\d\.]+)\)", coord_str)
    if m:
        lon, lat = m.groups()
        return float(lat), float(lon)
    return None, None

class PeopleProfile(ExtractorProfile):
    @property
    def name(self) -> str:
        return "trivia" # Keep backwards compatibility with 'trivia_dataset' naming

    def get_date_intervals(self) -> List[str]:
        intervals = []
        intervals.append('FILTER(?dod < "1000-01-01"^^xsd:dateTime)')
        for year in range(1000, 1500, 100):
            intervals.append(f'FILTER(?dod >= "{year}-01-01"^^xsd:dateTime && ?dod < "{year+100}-01-01"^^xsd:dateTime)')
        for year in range(1500, 1800, 50):
            intervals.append(f'FILTER(?dod >= "{year}-01-01"^^xsd:dateTime && ?dod < "{year+50}-01-01"^^xsd:dateTime)')
        for year in range(1800, 2030, 10):
            intervals.append(f'FILTER(?dod >= "{year}-01-01"^^xsd:dateTime && ?dod < "{year+10}-01-01"^^xsd:dateTime)')
        return intervals

    def get_phase1_query(self, date_filter: str) -> str:
        return f"""
        SELECT ?person ?links WHERE {{
          ?person wdt:P31 wd:Q5.
          ?person wdt:P570 ?dod.
          {date_filter}
          ?person wikibase:sitelinks ?links.
          FILTER(?links > 40)
        }}
        """

    def get_phase2_query(self, uris_str: str) -> str:
        return f"""
        SELECT ?person ?personLabel ?dob ?dod ?birthPlaceLabel ?deathPlaceLabel ?citizenshipLabel ?links ?birthCountryLabel ?deathCountryLabel ?occupationLabel ?birthCoords ?deathCoords ?namePl WHERE {{
          VALUES ?person {{ {uris_str} }}
          
          ?person wikibase:sitelinks ?links.
          OPTIONAL {{ ?person wdt:P570 ?dod. }}
          OPTIONAL {{ ?person wdt:P569 ?dob. }}
          OPTIONAL {{ 
            ?person wdt:P19 ?birthPlace. 
            OPTIONAL {{ ?birthPlace wdt:P17 ?birthCountry. }}
            OPTIONAL {{ ?birthPlace wdt:P625 ?birthCoords. }}
          }}
          OPTIONAL {{ 
            ?person wdt:P20 ?deathPlace. 
            OPTIONAL {{ ?deathPlace wdt:P17 ?deathCountry. }}
            OPTIONAL {{ ?deathPlace wdt:P625 ?deathCoords. }}
          }}
          OPTIONAL {{ ?person wdt:P27 ?citizenship. }}
          OPTIONAL {{ ?person wdt:P106 ?occupation. }}
          OPTIONAL {{ ?person rdfs:label ?namePl. FILTER(LANG(?namePl) = "pl") }}
          
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        """

    def parse_results(self, bindings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        people_map = {}

        for item in bindings:
            uri = item.get("person", {}).get("value")
            if not uri:
                continue
                
            if not all([
                item.get("dob", {}).get("value"),
                item.get("dod", {}).get("value"),
                item.get("birthPlaceLabel", {}).get("value"),
                item.get("birthCountryLabel", {}).get("value"),
                item.get("deathPlaceLabel", {}).get("value"),
                item.get("deathCountryLabel", {}).get("value"),
            ]):
                continue
            
            birth_lat, birth_lon = parse_coords(item.get("birthCoords", {}).get("value"))
            death_lat, death_lon = parse_coords(item.get("deathCoords", {}).get("value"))
                
            if uri not in people_map:
                people_map[uri] = {
                    "uri": uri,
                    "name_en": item.get("personLabel", {}).get("value"),
                    "name_pl": item.get("namePl", {}).get("value"),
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
                    "citizenships": set(),
                    "occupations": set(),
                    "links": int(item.get("links", {}).get("value", 0)) if "links" in item else 0,
                }
            else:
                if birth_lat and not people_map[uri]["birth_lat"]:
                    people_map[uri]["birth_lat"] = birth_lat
                    people_map[uri]["birth_lon"] = birth_lon
                if death_lat and not people_map[uri]["death_lat"]:
                    people_map[uri]["death_lat"] = death_lat
                    people_map[uri]["death_lon"] = death_lon
                if not people_map[uri]["name_pl"]:
                    people_map[uri]["name_pl"] = item.get("namePl", {}).get("value")
                
            cit = item.get("citizenshipLabel", {}).get("value")
            if cit:
                people_map[uri]["citizenships"].add(cit)
                
            occ = item.get("occupationLabel", {}).get("value")
            if occ:
                people_map[uri]["occupations"].add(occ)

        people = []
        for p in people_map.values():
            cits = list(p.pop("citizenships"))
            p["citizenship"] = ", ".join(sorted(cits)) if cits else None
            
            occs = sorted(p.pop("occupations"))
            p["occupation"] = ", ".join(occs) if occs else None
            p["category"] = get_category(occs)
            
            people.append(p)
            
        return people

    def post_process(self, items: List[Dict[str, Any]]) -> None:
        """Apply cleanup steps."""
        # 1. Missing name_pl filled from name_en
        for item in items:
            if not item.get("name_pl"):
                item["name_pl"] = item.get("name_en")
                
        # 2. Fill missing coordinates
        fill_missing_coordinates(items, 'birth_lat', 'birth_lon', 'birth_place', 'birth_country')
        fill_missing_coordinates(items, 'death_lat', 'death_lon', 'death_place', 'death_country')
        
        # 3. Fill missing citizenship
        for item in items:
            if not item.get("citizenship"):
                if item.get("birth_country"):
                    item["citizenship"] = item.get("birth_country")

    def calculate_hpi(self, item: Dict[str, Any]) -> float:
        """Calculate the Historical Popularity Index with regional penalties, era multiplier, and domain multiplier."""
        links = item.get('links', 0)
        pageviews = max(item.get('pageviews', 1), 1)
        
        # Core formula to balance historical significance against modern pageviews
        base_hpi = float((links ** 3) * (pageviews ** 0.5))
        
        # 1. Domain Multiplier
        category = item.get("category", "Other")
        domain_multiplier = 1.0
        if category in ["Science & Math", "Religion & Philosophy", "Medicine", "Exploration & Travel"]:
            domain_multiplier = 3.0
        elif category in ["Politics & Law", "Military", "Business & Economics"]:
            domain_multiplier = 2.0
        elif category in ["Arts & Literature"]:
            domain_multiplier = 1.5
        elif category in ["Music", "Film & Theater", "Sports"]:
            domain_multiplier = 0.5
            
        base_hpi *= domain_multiplier
        
        # 2. Regional Penalty
        regional_keywords = ["China", "India", "British Raj", "Qing", "Ming", "Tang", "Han dynasty", "Taiwan"]
        country_str = str(item.get("birth_country", "")) + " " + str(item.get("citizenship", ""))
        
        if any(keyword.lower() in country_str.lower() for keyword in regional_keywords):
            base_hpi *= 0.4
            
        # 3. Era Multiplier
        era_multiplier = 1.0
        dob_str = str(item.get('dob', ''))
        if dob_str and dob_str != 'None':
            is_bce = dob_str.startswith('-')
            year_str = dob_str[1:].split('-')[0] if is_bce else dob_str.split('-')[0]
            try:
                year = int(year_str)
                if is_bce:
                    year = -year
                
                if year < 1500:
                    era_multiplier = 2.0
                elif year < 1800:
                    era_multiplier = 1.5
                elif year < 1900:
                    era_multiplier = 1.0
                elif year < 1950:
                    era_multiplier = 0.7
                elif year < 2000:
                    era_multiplier = 0.4
                else:
                    era_multiplier = 0.1
            except ValueError:
                pass
                
        return float(base_hpi * era_multiplier)
