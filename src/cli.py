import argparse
import sys
import os

# Ensure the root directory is on the path so `src` imports work correctly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.core.pipeline import DataExtractor
from src.eda import run_eda

def main():
    parser = argparse.ArgumentParser(description="Wiki Trivia Extractor")
    parser.add_argument("--profile", type=str, default="people", choices=["people", "cities", "world_polish", "polish_only"], help="The extraction profile to use")
    parser.add_argument("--count", type=int, default=1000, help="Target number of items to extract")
    parser.add_argument("--data-dir", type=str, default="data", help="Directory to save output data")
    parser.add_argument("--eda", action="store_true", help="Run Exploratory Data Analysis instead of extracting")
    args = parser.parse_args()

    if args.profile == "people":
        from src.profiles.people import PeopleProfile
        profile = PeopleProfile()
        args.data_dir = os.path.join(args.data_dir, "global")
    elif args.profile == "cities":
        from src.profiles.cities import CitiesProfile
        profile = CitiesProfile()
        args.data_dir = os.path.join(args.data_dir, "cities")
    elif args.profile == "world_polish":
        from src.profiles.world_polish import WorldPolishProfile
        profile = WorldPolishProfile()
        args.data_dir = os.path.join(args.data_dir, "world_polish")
    elif args.profile == "polish_only":
        from src.profiles.polish_only import PolishOnlyProfile
        profile = PolishOnlyProfile()
        args.data_dir = os.path.join(args.data_dir, "polish_only")
    else:
        print(f"Unknown profile: {args.profile}")
        sys.exit(1)

    if args.eda:
        data_path = os.path.join(args.data_dir, f"{profile.name}_dataset.parquet")
        run_eda(data_path)
    else:
        extractor = DataExtractor(profile=profile, target_count=args.count, data_dir=args.data_dir)
        extractor.run()

if __name__ == "__main__":
    main()
