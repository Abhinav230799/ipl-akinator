import pandas as pd
import os

def prepare_akinator_data(file_path='ipl_players_dataset.csv'):
    print(f"--- Preparing Player List ---")
    
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return

    # Load and clean
    df = pd.read_csv(file_path, encoding='utf-8-sig')
    df.columns = [c.strip().lower() for c in df.columns]
    
    # We only keep the name and the notable fact (if available)
    # This is all the AI needs to be a genius.
    essential_df = df[['player_name', 'notable_fact']]
    
    essential_df.to_csv('ipl_players_cleaned.csv', index=False)
    print(f"--- SUCCESS: Created 'ipl_players_cleaned.csv' with {len(essential_df)} names. ---")

if __name__ == "__main__":
    prepare_akinator_data()