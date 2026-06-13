import pandas as pd
import numpy as np

df = pd.read_parquet('data/trivia_dataset.parquet')
df['multiplier'] = df['hpi'] / (df['links'] * df['pageviews'])
df['multiplier'] = df['multiplier'].fillna(1).replace([np.inf, -np.inf], 1)

df['hpi_new'] = (df['links'] ** 3) * np.sqrt(df['pageviews']) * df['multiplier']
df_new = df.sort_values('hpi_new', ascending=False).reset_index(drop=True)
df_new['rank_new'] = df_new.index + 1

names = ['Jesus', 'William Shakespeare', 'Hammurabi', 'Eratosthenes', 'Hugo Chávez', 'Epictetus', 'Jan Hus', 'Pol Pot', 'Diocletian', 'Friedrich Engels', 'Gregor Mendel', 'Eva Braun', 'Leonid Brezhnev']
print('\n--- Rank by links^3 * sqrt(pageviews) * Standard Era ---')
for n in names:
    match = df_new[df_new['name'].str.contains(n, case=False, na=False)]
    if not match.empty:
        print(f'{n:20s}: Rank {match.iloc[0]["rank_new"]}')

print('\nTop 20:')
print(df_new[['name', 'links', 'pageviews', 'hpi_new']].head(20).to_string())
