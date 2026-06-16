from dotenv import load_dotenv
import os
from sqlalchemy import create_engine, text

load_dotenv()
print("USER:", os.getenv("DB_USER"))

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

with engine.connect() as conn:
    result = conn.execute(text("SELECT version();"))
    print("Connected! PostgreSQL version:")
    print(result.fetchone()[0])
