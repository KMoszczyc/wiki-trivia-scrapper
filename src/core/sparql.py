import time
import requests
import json
from typing import List, Dict, Any

_session = requests.Session()

def run_query(query: str, description: str = "") -> List[Dict[str, Any]]:
    """
    Executes a SPARQL query against Wikidata with robust retries, exponential backoff,
    and handling of rate limits and timeouts.
    """
    url = "https://query.wikidata.org/sparql"
    headers = {
        "User-Agent": "wiki-trivia-bot-v14/1.0 (trivia-miner@example.com)",
        "Accept": "application/sparql-results+json",
        "Connection": "close",
    }
    
    max_attempts = 12
    for attempt in range(max_attempts):
        wait = min(15 * (2 ** attempt), 30) # Capped at 30s
        try:
            # Switch to POST to avoid chunked transfer issues common with large GET queries on Wikidata
            resp = _session.post(url, data={"query": query}, headers=headers, timeout=(60, 120))
            resp.raise_for_status()
            raw = resp.content
            return json.loads(raw)["results"]["bindings"]
        except (json.JSONDecodeError, requests.exceptions.JSONDecodeError):
            print(f"[{description}] Truncated JSON (attempt {attempt+1}/{max_attempts}), retrying in {wait}s...")
            time.sleep(wait)
        except requests.exceptions.HTTPError:
            if resp.status_code == 429:
                print(f"[{description}] Rate limited (attempt {attempt+1}/{max_attempts}), waiting 60s...")
                time.sleep(60)
            else:
                print(f"[{description}] HTTP {resp.status_code} (attempt {attempt+1}/{max_attempts}), waiting {wait}s...")
                time.sleep(wait)
        except Exception as e:
            print(f"[{description}] Error (attempt {attempt+1}/{max_attempts}), waiting {wait}s... {e}")
            time.sleep(wait)
            
    print(f"[{description}] Failed completely after {max_attempts} retries.")
    return []
