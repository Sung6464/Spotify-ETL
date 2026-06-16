import pandas as pd
import os

def extract(file_path: str) -> pd.DataFrame:
    """
    Extracts raw data from a CSV file.
    
    Parameters:
        file_path (str): Path to the source CSV file.
        
    Returns:
        pd.DataFrame: Loaded raw data.
    """
    print(f"Extracting data from {file_path}...")
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Source file not found at: {file_path}")
    
    df = pd.read_csv(file_path)
    print(f"Extraction successful. Loaded {len(df)} rows.")
    return df
