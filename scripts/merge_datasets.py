import os
import pandas as pd

def merge_datasets():
    world_polish_path = 'data/world_polish/world_polish_dataset.parquet'
    polish_only_path = 'data/polish_only/polish_only_dataset.parquet'
    
    if not os.path.exists(world_polish_path) or not os.path.exists(polish_only_path):
        print("Error: Both world_polish and polish_only datasets must exist first.")
        return
        
    df_world = pd.read_parquet(world_polish_path)
    df_polish = pd.read_parquet(polish_only_path)
    
    print(f"Loaded {len(df_world)} World-Polish figures and {len(df_polish)} Polish-Only figures.")
    
    # Take top 1000 from world just in case we need to dip deep for replacements
    df_world = df_world.head(1000).copy()
    df_polish = df_polish.head(300).copy()
    
    df_world['dataset_origin'] = 'world_polish'
    df_polish['dataset_origin'] = 'polish_only'
    
    # We use 'links' and 'dob' to uniquely identify a person
    df_polish['unique_key'] = df_polish['links'].astype(str) + "_" + df_polish['dob'].astype(str)
    df_world['unique_key'] = df_world['links'].astype(str) + "_" + df_world['dob'].astype(str)
    
    # Strip Polish-only figures from the World dataset to avoid duplicates
    polish_keys = set(df_polish['unique_key'].tolist())
    df_world_clean = df_world[~df_world['unique_key'].isin(polish_keys)].head(700)
    
    # Zipper Merge Algorithm
    # For every 10 spots, we take 7 from world_polish and 3 from polish_only
    merged_rows = []
    
    world_idx = 0
    polish_idx = 0
    
    while world_idx < len(df_world_clean) or polish_idx < len(df_polish):
        # Take 7 from world
        for _ in range(7):
            if world_idx < len(df_world_clean):
                merged_rows.append(df_world_clean.iloc[world_idx])
                world_idx += 1
                
        # Take 3 from polish
        for _ in range(3):
            if polish_idx < len(df_polish):
                merged_rows.append(df_polish.iloc[polish_idx])
                polish_idx += 1
                
    df_merged = pd.DataFrame(merged_rows)
    df_merged = df_merged.drop(columns=['unique_key'])
    df_merged = df_merged.reset_index(drop=True)
    
    out_dir = 'data/merged'
    os.makedirs(out_dir, exist_ok=True)
    
    csv_path = os.path.join(out_dir, 'merged_dataset.csv')
    parquet_path = os.path.join(out_dir, 'merged_dataset.parquet')
    
    df_merged.to_csv(csv_path, index=False)
    df_merged.to_parquet(parquet_path, index=False)
    
    print(f"\nSuccessfully merged into {len(df_merged)} items using Proportional Zipper Merge!")
    print(f"Saved to {csv_path} and {parquet_path}")
    print("\nDataset Composition:")
    print(df_merged['dataset_origin'].value_counts())

if __name__ == "__main__":
    merge_datasets()
