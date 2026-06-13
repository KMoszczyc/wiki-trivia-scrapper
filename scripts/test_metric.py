import pandas as pd
import requests
import time

HEADERS = {"User-Agent": "wiki-trivia-bot-v14/1.0 (trivia-miner@example.com)"}

def test_pageviews():
    df = pd.read_parquet("data/trivia_dataset.parquet")
    
    # Let's test a few specific names
    names = ["Caligula", "J. Robert Oppenheimer", "Fibonacci", "Marlene Dietrich", "Rabindranath Tagore", "Li Bai", "Jorge Luis Borges"]
    
    # We need to map them to exact wiki titles if possible.
    # We will search the dataframe for these names to see how they are spelled in the `name` column.
    test_titles = []
    for n in names:
        match = df[df['name_en'].str.contains(n, case=False, na=False)]
        if not match.empty:
            test_titles.append(match.iloc[0]['name_en'])
        else:
            print(f"Name {n} not found in df!")
            test_titles.append(n)
            
    print("Testing titles:", test_titles)
    
    params = {
        "action": "query",
        "prop": "pageviews",
        "titles": "|".join(test_titles),
        "format": "json"
    }
    resp = requests.get("https://en.wikipedia.org/w/api.php", params=params, headers=HEADERS)
    data = resp.json()
    
    pages = data.get("query", {}).get("pages", {})
    for page_id, page_data in pages.items():
        title = page_data.get("title")
        pviews = page_data.get("pageviews", {})
        total_views = sum(v for v in pviews.values() if v is not None)
        # Find sitelinks from df
        slinks = df[df['name_en'] == title]['links'].values
        sl = slinks[0] if len(slinks) > 0 else 0
        print(f"{title:30s} | Sitelinks: {sl:<4} | 60d Pageviews: {total_views}")

if __name__ == "__main__":
    test_pageviews()
