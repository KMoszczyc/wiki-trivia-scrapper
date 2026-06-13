import os
import json
import time
import pandas as pd
from typing import List, Dict, Any

from src.profiles.base import ExtractorProfile
from src.core.sparql import run_query
from src.core.wikipedia import fetch_descriptions, fetch_total_pageviews

class DataExtractor:
    def __init__(self, profile: ExtractorProfile, target_count: int = 1000, data_dir: str = "data"):
        self.profile = profile
        self.target_count = target_count
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)
        
    def _phase1_discovery(self) -> List[Dict[str, Any]]:
        cache_path = os.path.join(self.data_dir, f"{self.profile.name}_phase1_cache.json")
        if os.path.exists(cache_path):
            print("--- PHASE 1: Loading from cache ---")
            with open(cache_path, "r", encoding="utf-8") as f:
                all_uri_bindings = json.load(f)
            print(f"Loaded {len(all_uri_bindings)} items from {cache_path}")
            return all_uri_bindings
            
        print(f"--- PHASE 1: Discovering ALL items for {self.profile.name} ---")
        all_uri_bindings = []
        intervals = self.profile.get_date_intervals()
        
        for i, date_filter in enumerate(intervals):
            print(f"Scanning interval {i+1}/{len(intervals)}: {date_filter.replace('FILTER(', '').replace(')', '')}")
            query = self.profile.get_phase1_query(date_filter)
            bindings = run_query(query, description=f"Interval {i}")
            
            if not bindings:
                print(f"   WARNING: 0 results — retrying after 60s cooldown...")
                time.sleep(60)
                bindings = run_query(query, description=f"Interval {i} (retry)")
            if not bindings:
                print(f"   CRITICAL: Interval {i} returned 0 after full retry. Skipping.")
            
            all_uri_bindings.extend(bindings)
            print(f"   Found {len(bindings)} items. Global pool so far: {len(all_uri_bindings)}")
            time.sleep(2)
            
        print("\\n--- Phase 1 Complete! ---")
        print(f"Total items found: {len(all_uri_bindings)}")
        
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(all_uri_bindings, f)
        print(f"Phase 1 results saved to {cache_path}")
        return all_uri_bindings

    def _extract_uris(self, chunk: List[Dict[str, Any]]) -> List[str]:
        uri_strings = []
        for item in chunk:
            uri_val = None
            for k, v in item.items():
                if v.get('type') == 'uri':
                    uri_val = v['value']
                    break
            
            if uri_val:
                q_num = uri_val.split("/")[-1]
                uri_strings.append(f"wd:{q_num}")
        return uri_strings

    def _phase2_details(self, all_uri_bindings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        print("Sorting entire global pool by popularity...")
        all_uri_bindings.sort(key=lambda x: int(x.get('links', {}).get('value', 0)), reverse=True)
        
        print(f"\\n--- PHASE 2: Fetching Details for Top Candidates ---")
        final_items = []
        chunk_size = 100
        
        for i in range(0, len(all_uri_bindings), chunk_size):
            chunk = all_uri_bindings[i:i+chunk_size]
            uri_strings = self._extract_uris(chunk)
                
            values_str = " ".join(uri_strings)
            print(f"Fetching details chunk {i} to {i+len(chunk)}...")
            query = self.profile.get_phase2_query(values_str)
            bindings = run_query(query, description=f"Details Chunk {i}")
            
            parsed_chunk = self.profile.parse_results(bindings)
            parsed_chunk.sort(key=lambda x: x.get("links", 0), reverse=True)
            
            for item in parsed_chunk:
                final_items.append(item)
                
            if len(final_items) >= self.target_count * 2:
                print(f"\\n*** SUFFICIENT POOL REACHED for HPI ranking: {len(final_items)} items! ***")
                return final_items
            
            print(f"   Valid fully-populated items found in this chunk: {len(parsed_chunk)}")
            print(f"   Total valid items collected: {len(final_items)} / {self.target_count}")
            time.sleep(3)
            
        return final_items

    def _rank_and_truncate(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        # Deduplicate items by URI to prevent duplicate entries
        unique_items = {}
        for item in items:
            uri = item.get('uri')
            if uri and uri not in unique_items:
                unique_items[uri] = item
        items = list(unique_items.values())

        print("\n--- PHASE 4: Calculating Historical Popularity Index (HPI) ---")
        for item in items:
            item['hpi'] = self.profile.calculate_hpi(item)
            
        items.sort(key=lambda x: x.get('hpi', 0), reverse=True)
        items = items[:self.target_count]
        print(f"Truncated down to the top {len(items)} items by HPI.")
        return items

    def _save_results(self, items: List[Dict[str, Any]]) -> None:
        csv_path = os.path.join(self.data_dir, f"{self.profile.name}_dataset.csv")
        parquet_path = os.path.join(self.data_dir, f"{self.profile.name}_dataset.parquet")
            
        df = pd.DataFrame(items)
        df.to_csv(csv_path, index=False)
        try:
            df.to_parquet(parquet_path, index=False)
        except ImportError:
            pass
            
        print(f"Finished pipeline for {self.profile.name}. Outputs saved to {self.data_dir}/")

    def run(self):
        # Phase 1
        all_bindings = self._phase1_discovery()
        
        # Phase 2
        items = self._phase2_details(all_bindings)
        
        # Phase 3
        fetch_descriptions(items, lang=self.profile.wiki_language)
        fetch_total_pageviews(items, lang=self.profile.wiki_language)
        
        # Phase 4
        if hasattr(self.profile, 'post_process'):
            self.profile.post_process(items)
            
        items = self._rank_and_truncate(items)
        self._save_results(items)
