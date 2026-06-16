import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_engine():
    """
    Creates and returns a SQLAlchemy database engine using credentials from the environment.
    """
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "spotify_etl")
    db_user = os.getenv("DB_USER", "shlok")
    db_password = os.getenv("DB_PASSWORD", "")
    
    connection_uri = f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    return create_engine(connection_uri)

def create_table(engine):
    """
    Reads the SQL script from sql/create_tables.sql and runs it to set up the database table schema.
    """
    print("Executing database schema setup...")
    sql_path = "sql/create_tables.sql"
    if not os.path.exists(sql_path):
        raise FileNotFoundError(f"SQL schema file not found at: {sql_path}")
        
    with open(sql_path, "r") as file:
        sql_script = file.read()
        
    # Execute SQL script using connection transaction block
    with engine.begin() as conn:
        conn.execute(text(sql_script))
    print("Database tables initialized successfully.")

def load(df: pd.DataFrame, engine) -> None:
    """
    Ingests the pandas DataFrame into the 'spotify_tracks' database table.
    """
    table_name = "spotify_tracks"
    print(f"Loading {len(df)} records into table '{table_name}'...")
    
    # Ingest using to_sql with append since create_table handles drops/creation
    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="append",
        index=False
    )
    print("Data loading completed successfully.")
