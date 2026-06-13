import pandas as pd
import numpy as np
df = pd.read_parquet('data/trivia_dataset.parquet')
df['multiplier'] = df['hpi'] / (df['links'] * df['pageviews'])
df['multiplier'] = df['multiplier'].fillna(1).replace([np.inf, -np.inf], 1)

df['hpi_log'] = (df['links'] ** 3) * np.log10(df['pageviews'].replace(0, 1)) * df['multiplier']
df_log = df.sort_values('hpi_log', ascending=False).reset_index(drop=True)
df_log['rank_log'] = df_log.index + 1

names = ['Jesus', 'William Shakespeare', 'Hammurabi', 'Eratosthenes', 'Hugo Chávez', 'Epictetus', 'Jan Hus', 'Pol Pot', 'Diocletian', 'Friedrich Engels', 'Gregor Mendel', 'Eva Braun', 'Leonid Brezhnev']
print('\n--- Rank by links^3 * log10(pageviews) * Standard Era ---')
for n in names:
    match = df_log[df_log['name'].str.contains(n, case=False, na=False)]
    if not match.empty:
        print(f'{n:20s}: Rank {match.iloc[0]["rank_log"]}')

print('\nTop 20:')
print(df_log[['name', 'links', 'pageviews', 'hpi_log']].head(20).to_string())
