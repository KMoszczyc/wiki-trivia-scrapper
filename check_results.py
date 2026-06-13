import pandas as pd
df = pd.read_parquet('data/trivia_dataset.parquet')
print('--- TOP 20 ---')
print(df[['name', 'category', 'links', 'pageviews', 'hpi']].head(20).to_string())

print('\n--- TARGETS ---')
names = ['Jesus', 'Hammurabi', 'Eratosthenes', 'Hugo Chávez', 'Epictetus', 'Jan Hus', 'Pol Pot', 'Diocletian', 'Friedrich Engels', 'Gregor Mendel', 'Eva Braun', 'Leonid Brezhnev', 'Michael Jackson']
for n in names:
    match = df[df['name'].str.contains(n, case=False, na=False)]
    if not match.empty:
        rank = match.index[0] + 1
        hpi = match.iloc[0]['hpi']
        category = match.iloc[0]['category']
        print(f'{n:20s}: Rank {rank} (HPI: {hpi:.1f}, Category: {category})')
    else:
        print(f'{n:20s}: Not in Top 1000')
