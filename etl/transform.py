import pandas as pd

def transform(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transforms and cleans the raw Spotify dataset:
    - Drops redundant columns.
    - Filters out rows with missing critical attributes.
    - Sorts by popularity to keep the most popular version when deduplicating.
    - Deduplicates records based on track_id.
    - Ensures clean and correct types.
    
    Parameters:
        df (pd.DataFrame): Raw DataFrame.
        
    Returns:
        pd.DataFrame: Cleaned and transformed DataFrame.
    """
    print("Transforming and cleaning data...")
    
    initial_rows = len(df)
    
    # 1. Drop the redundant index column if it exists
    df_clean = df.drop(columns=["Unnamed: 0"], errors="ignore")
    
    # 2. Handle missing values in essential columns
    # We must have at least track_id and track_name to identify the track
    df_clean = df_clean.dropna(subset=["track_id", "track_name"])
    rows_after_dropna = len(df_clean)
    if initial_rows - rows_after_dropna > 0:
        print(f"Dropped {initial_rows - rows_after_dropna} rows due to missing track_id or track_name.")
    
    # Fill remaining text columns null values with empty string or 'Unknown'
    df_clean["artists"] = df_clean["artists"].fillna("Unknown")
    df_clean["album_name"] = df_clean["album_name"].fillna("Unknown")
    df_clean["track_genre"] = df_clean["track_genre"].fillna("Unknown")
    
    # 3. Deduplicate by track_id
    # Sort by popularity descending first so we keep the most popular version of any duplicate track
    df_clean = df_clean.sort_values(by="popularity", ascending=False)
    df_clean = df_clean.drop_duplicates(subset=["track_id"], keep="first")
    
    rows_after_dedup = len(df_clean)
    print(f"Deduplicated track_id: kept {rows_after_dedup} rows (dropped {rows_after_dropna - rows_after_dedup} duplicates).")
    
    # 4. Standardize types
    df_clean["explicit"] = df_clean["explicit"].astype(bool)
    df_clean["popularity"] = df_clean["popularity"].astype(int)
    df_clean["duration_ms"] = df_clean["duration_ms"].astype(int)
    df_clean["key"] = df_clean["key"].astype(int)
    df_clean["mode"] = df_clean["mode"].astype(int)
    df_clean["time_signature"] = df_clean["time_signature"].astype(int)
    
    # Reset index
    df_clean = df_clean.reset_index(drop=True)
    
    print(f"Transformation complete. Ready to load {len(df_clean)} tracks.")
    return df_clean
