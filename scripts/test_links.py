import pandas as pd
df = pd.read_parquet('data/trivia_dataset.parquet')
df = df.sort_values('links', ascending=False).reset_index(drop=True)
df['rank'] = df.index + 1
names = ['Jesus', 'William Shakespeare', 'Hammurabi', 'Hugo Chávez', 'Jan Hus', 'Pol Pot', 'Diocletian', 'Friedrich Engels']
for n in names:
    match = df[df['name'].str.contains(n, case=False, na=False)]
    if not match.empty:
        print(f'{n:20s}: Links {match.iloc[0]["links"]}, Rank {match.iloc[0]["rank"]}')
