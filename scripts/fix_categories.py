import json
import pandas as pd
from src.profiles.people import get_category, PeopleProfile

with open('data/trivia_dataset.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

profile = PeopleProfile()

for item in items:
    # Re-evaluate category
    occupations_str = item.get('occupation')
    if occupations_str:
        occs = [o.strip() for o in occupations_str.split(',')]
        item['category'] = get_category(occs)
    
    # Re-calculate HPI
    item['hpi'] = profile.calculate_hpi(item)

# Sort and truncate
items.sort(key=lambda x: x.get('hpi', 0), reverse=True)
items = items[:1000]

# Save
with open('data/trivia_dataset.json', 'w', encoding='utf-8') as f:
    json.dump(items, f, indent=4, ensure_ascii=False)
    
df = pd.DataFrame(items)
df.to_csv('data/trivia_dataset.csv', index=False)
df.to_parquet('data/trivia_dataset.parquet', index=False)
print("Categories and HPI recalculated and saved!")
