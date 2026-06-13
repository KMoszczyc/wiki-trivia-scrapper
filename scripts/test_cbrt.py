import pandas as pd
import numpy as np

df = pd.read_parquet('data/trivia_dataset.parquet')
df['multiplier'] = df['hpi'] / (df['links'] * df['pageviews'])
df['multiplier'] = df['multiplier'].fillna(1).replace([np.inf, -np.inf], 1)

df['hpi_cbrt'] = (df['links'] ** 3) * (df['pageviews'] ** 0.33) * df['multiplier']
df_cbrt = df.sort_values('hpi_cbrt', ascending=False).reset_index(drop=True)
df_cbrt['rank_cbrt'] = df_cbrt.index + 1

names = ['Jesus', 'William Shakespeare', 'Hammurabi', 'Eratosthenes', 'Hugo Chávez', 'Epictetus', 'Jan Hus', 'Pol Pot', 'Diocletian', 'Friedrich Engels', 'Gregor Mendel', 'Eva Braun', 'Leonid Brezhnev']
print('\n--- Rank by links^3 * pageviews^0.33 * Standard Era ---')
for n in names:
    match = df_cbrt[df_cbrt['name'].str.contains(n, case=False, na=False)]
    if not match.empty:
        print(f'{n:20s}: Rank {match.iloc[0]["rank_cbrt"]}')

print('\nTop 20:')
print(df_cbrt[['name', 'links', 'pageviews', 'hpi_cbrt']].head(20).to_string())
