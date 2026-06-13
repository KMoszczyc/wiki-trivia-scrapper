import pandas as pd
import numpy as np

df = pd.read_parquet('data/trivia_dataset.parquet')
df['multiplier'] = df['hpi'] / (df['links'] * df['pageviews'])
df['multiplier'] = df['multiplier'].fillna(1).replace([np.inf, -np.inf], 1)

def get_old_era(dob_str):
    if pd.isna(dob_str) or dob_str == 'None': return 1.0
    try:
        is_bce = dob_str.startswith('-')
        year_str = dob_str[1:].split('-')[0] if is_bce else dob_str.split('-')[0]
        year = int(year_str)
        if is_bce: year = -year
        if year < 1500: return 2.0
        elif year < 1800: return 1.5
        elif year < 1900: return 1.0
        elif year < 1950: return 0.7
        elif year < 2000: return 0.4
        else: return 0.1
    except: return 1.0

df['old_era'] = df['dob'].apply(get_old_era)
df['region'] = df['multiplier'] / df['old_era']

def get_extreme_era(dob_str):
    if pd.isna(dob_str) or dob_str == 'None': return 1.0
    try:
        is_bce = dob_str.startswith('-')
        year_str = dob_str[1:].split('-')[0] if is_bce else dob_str.split('-')[0]
        year = int(year_str)
        if is_bce: year = -year
        if year < 1500: return 20.0
        elif year < 1800: return 10.0
        elif year < 1900: return 2.0
        elif year < 1950: return 1.0
        elif year < 2000: return 0.1
        else: return 0.01
    except: return 1.0

df['new_era'] = df['dob'].apply(get_extreme_era)
df['new_multiplier'] = df['region'] * df['new_era']

df['hpi_new'] = (df['links'] ** 3) * np.sqrt(df['pageviews']) * df['new_multiplier']
df_new = df.sort_values('hpi_new', ascending=False).reset_index(drop=True)
df_new['rank_new'] = df_new.index + 1

names = ['Jesus', 'William Shakespeare', 'Hammurabi', 'Eratosthenes', 'Hugo Chávez', 'Epictetus', 'Jan Hus', 'Pol Pot', 'Diocletian', 'Friedrich Engels', 'Gregor Mendel', 'Eva Braun', 'Leonid Brezhnev']
print('\n--- Rank by links^3 * sqrt(pageviews) * Ultra Extreme Era ---')
for n in names:
    match = df_new[df_new['name'].str.contains(n, case=False, na=False)]
    if not match.empty:
        print(f'{n:20s}: Rank {match.iloc[0]["rank_new"]}')
