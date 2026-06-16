import pandas as pd
from etl.load import get_engine
from sqlalchemy import text

def run_analysis():
    # Setup database connection
    engine = get_engine()
    
    # Define analytical queries
    queries = {
        "1. Top 10 Most Popular Tracks": """
            SELECT track_name, artists, album_name, popularity, track_genre 
            FROM spotify_tracks 
            ORDER BY popularity DESC 
            LIMIT 10;
        """,
        "2. Top 10 Genres by Track Count and Average Popularity": """
            SELECT track_genre, COUNT(*) as track_count, ROUND(AVG(popularity)::numeric, 2) as avg_popularity 
            FROM spotify_tracks 
            GROUP BY track_genre 
            ORDER BY track_count DESC 
            LIMIT 10;
        """,
        "3. Top 10 Loudest Genres (Average dB)": """
            SELECT track_genre, ROUND(AVG(loudness)::numeric, 2) as avg_loudness_db
            FROM spotify_tracks
            GROUP BY track_genre
            ORDER BY avg_loudness_db DESC
            LIMIT 10;
        """,
        "4. Average Song Duration by Genre (Top 10 Longest)": """
            SELECT track_genre, ROUND((AVG(duration_ms) / 60000.0)::numeric, 2) as avg_duration_minutes
            FROM spotify_tracks
            GROUP BY track_genre
            ORDER BY avg_duration_minutes DESC
            LIMIT 10;
        """,
        "5. Audio Features grouped by Popularity Buckets": """
            SELECT 
                ((width_bucket(popularity, 0, 100, 10) - 1) * 10)::text || '-' || (width_bucket(popularity, 0, 100, 10) * 10)::text as popularity_range,
                COUNT(*) as track_count,
                ROUND(AVG(danceability)::numeric, 3) as avg_danceability,
                ROUND(AVG(energy)::numeric, 3) as avg_energy,
                ROUND(AVG(valence)::numeric, 3) as avg_valence,
                ROUND(AVG(tempo)::numeric, 2) as avg_tempo
            FROM spotify_tracks
            GROUP BY width_bucket(popularity, 0, 100, 10)
            ORDER BY width_bucket(popularity, 0, 100, 10) DESC;
        """
    }
    
    with engine.connect() as conn:
        for title, query in queries.items():
            print("\n" + "=" * 80)
            print(f" {title} ")
            print("=" * 80)
            try:
                df = pd.read_sql(text(query), conn)
                print(df.to_string(index=False))
            except Exception as e:
                print(f"Error executing query: {e}")
            print("=" * 80)

if __name__ == "__main__":
    run_analysis()
