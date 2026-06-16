from etl.extract import extract
from etl.transform import transform
from etl.load import load, get_engine, create_table

RAW_FILE = "data/dataset.csv"

def run_pipeline():
    print("--- Starting ETL Pipeline ---")
    
    df_raw = extract(RAW_FILE)
    df_clean = transform(df_raw)
    
    engine = get_engine()
    create_table(engine)
    load(df_clean, engine)
    
    print("--- Pipeline Complete ---")

if __name__ == "__main__":
    run_pipeline()