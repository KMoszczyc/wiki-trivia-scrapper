import pandas as pd
import matplotlib.pyplot as plt
import os

def run_eda(data_path: str):
    """
    Performs Exploratory Data Analysis on the dataset and prints basic stats.
    """
    print(f"--- Exploratory Data Analysis for {data_path} ---")
    if not os.path.exists(data_path):
        print(f"File not found: {data_path}")
        return

    if data_path.endswith('.parquet'):
        df = pd.read_parquet(data_path)
    elif data_path.endswith('.csv'):
        df = pd.read_csv(data_path)
    else:
        print("Unsupported format for EDA.")
        return

    print(f"Total Records: {len(df)}")
    
    print("\n--- Missing Values (Null Counts) ---")
    null_counts = df.isnull().sum()
    print(null_counts[null_counts > 0].to_string() if null_counts.sum() > 0 else "No missing values!")
    
    print("\n--- Exact Duplicates ---")
    dupes = df.duplicated().sum()
    print(f"Found {dupes} exact duplicate rows.")

    print("\n--- Top Categories ---")
    if "category" in df.columns:
        print(df["category"].value_counts().head(10).to_string())

    print("\n--- Top Occupations ---")
    if "occupation" in df.columns:
        # occupations are comma-separated
        all_occs = df["occupation"].dropna().str.split(", ").explode()
        print(all_occs.value_counts().head(10).to_string())

    # Example plot: Top 10 birth countries
    if "birth_country" in df.columns:
        top_countries = df["birth_country"].value_counts().head(10)
        plt.figure(figsize=(10, 6))
        top_countries.plot(kind="bar", color="skyblue")
        plt.title("Top 10 Birth Countries")
        plt.ylabel("Count")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        plot_path = data_path.replace(".parquet", "_countries.png").replace(".csv", "_countries.png")
        plt.savefig(plot_path)
        print(f"\nSaved Top Countries plot to {plot_path}")

    print("\nEDA Complete.")
