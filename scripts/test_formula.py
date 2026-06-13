import pandas as pd
import numpy as np

df = pd.read_parquet('data/trivia_dataset.parquet')
df['multiplier'] = df['hpi'] / (df['links'] * df['pageviews'])
df['multiplier'] = df['multiplier'].fillna(1).replace([np.inf, -np.inf], 1)

df['hpi_sq'] = (df['links'] ** 2) * df['pageviews'] * df['multiplier']
df_sq = df.sort_values('hpi_sq', ascending=False).reset_index(drop=True)
df_sq['rank_sq'] = df_sq.index + 1

df['hpi_cb'] = (df['links'] ** 3) * df['pageviews'] * df['multiplier']
df_cb = df.sort_values('hpi_cb', ascending=False).reset_index(drop=True)
df_cb['rank_cb'] = df_cb.index + 1

df['hpi_sqrt'] = (df['links'] ** 2) * np.sqrt(df['pageviews']) * df['multiplier']
df_sqrt = df.sort_values('hpi_sqrt', ascending=False).reset_index(drop=True)
df_sqrt['rank_sqrt'] = df_sqrt.index + 1

names = ['Jesus', 'William Shakespeare', 'Hammurabi', 'Eratosthenes', 'Hugo Chávez', 'Epictetus', 'Jan Hus', 'Pol Pot', 'Diocletian', 'Friedrich Engels', 'Gregor Mendel']

print('\n--- Rank of specific figures by links^2 * pageviews ---')
for n in names:
    match = df_sq[df_sq['name'].str.contains(n, case=False, na=False)]
    if not match.empty:
        print(f'{n:20s}: Rank {match.iloc[0]["rank_sq"]}')

print('\n--- Rank of specific figures by links^3 * pageviews ---')
for n in names:
    match = df_cb[df_cb['name'].str.contains(n, case=False, na=False)]
    if not match.empty:
        print(f'{n:20s}: Rank {match.iloc[0]["rank_cb"]}')

print('\n--- Rank of specific figures by links^2 * sqrt(pageviews) ---')
for n in names:
    match = df_sqrt[df_sqrt['name'].str.contains(n, case=False, na=False)]
    if not match.empty:
        print(f'{n:20s}: Rank {match.iloc[0]["rank_sqrt"]}')
