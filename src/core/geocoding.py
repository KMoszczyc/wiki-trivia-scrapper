import time
import requests
import pandas as pd
from typing import List, Dict, Any

def fill_missing_coordinates(items: List[Dict[str, Any]], lat_field: str, lon_field: str, place_field: str, country_field: str) -> None:
    """Geocode missing coordinates using Open-Meteo."""
    missing = [item for item in items if pd.isna(item.get(lat_field)) or item.get(lat_field) is None]
    if not missing:
        return
        
    print(f"\nGeocoding {len(missing)} missing {lat_field} coordinates...")
    for item in missing:
        place = item.get(place_field)
        country = item.get(country_field)
        if not place or pd.isna(place): 
            continue
            
        query = f"{place}"
        if country and not pd.isna(country):
            query += f", {country}"
        
        try:
            resp = requests.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": query, "count": 1, "format": "json"},
                timeout=10
            )
            data = resp.json()
            if "results" not in data or not data["results"]:
                # Fallback: try just the place name without country (helpful for historical names)
                time.sleep(0.5)
                resp = requests.get(
                    "https://geocoding-api.open-meteo.com/v1/search",
                    params={"name": place, "count": 1, "format": "json"},
                    timeout=10
                )
                data = resp.json()
            
            if "results" in data and data["results"]:
                res = data["results"][0]
                item[lat_field] = float(res['latitude'])
                item[lon_field] = float(res['longitude'])
                print(f"  Geocoded: {query} -> {res['latitude']}, {res['longitude']}")
            else:
                print(f"  Could not geocode: {query}")
            time.sleep(0.5)
        except Exception as e:
            print(f"  Geocode error for {query}: {e}")
            time.sleep(2)
