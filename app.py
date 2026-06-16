import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from etl.load import get_engine
from sqlalchemy import text

# Set page configuration to wide layout and set page title
st.set_page_config(
    page_title="Spotify Tracks Insights Dashboard",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling to create a modern dark/glow theme UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Sleek container headers */
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(5px);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        border-color: #1DB954; /* Spotify Green */
    }
    .metric-value {
        font-size: 32px;
        font-weight: 800;
        color: #1DB954;
        margin: 5px 0;
    }
    .metric-label {
        font-size: 14px;
        color: #B3B3B3;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        font-weight: 600;
    }
    
    /* Section headers styling */
    .section-header {
        font-size: 24px;
        font-weight: 800;
        color: #FFFFFF;
        border-left: 5px solid #1DB954;
        padding-left: 12px;
        margin: 20px 0;
    }
    
    /* Header/Hero banner */
    .hero-banner {
        background: linear-gradient(135deg, #1DB954 0%, #191414 100%);
        border-radius: 20px;
        padding: 40px;
        margin-bottom: 30px;
        text-align: left;
        box-shadow: 0 10px 30px rgba(29, 185, 84, 0.15);
    }
    .hero-title {
        font-size: 42px;
        font-weight: 800;
        color: #FFFFFF;
        margin: 0;
    }
    .hero-subtitle {
        font-size: 18px;
        color: #E0E0E0;
        margin-top: 10px;
        font-weight: 300;
    }
</style>
""", unsafe_allow_html=True)

# Database loader using cache to optimize performance
@st.cache_data(ttl=600)  # Cache data for 10 minutes
def load_spotify_data():
    try:
        engine = get_engine()
        with engine.connect() as conn:
            query = "SELECT * FROM spotify_tracks"
            df = pd.read_sql(text(query), conn)
            return df
    except Exception as e:
        st.error(f"Error connecting to database: {e}")
        return pd.DataFrame()

# Load data
df = load_spotify_data()

if df.empty:
    st.warning("⚠️ No data loaded. Please ensure that the ETL pipeline has successfully loaded data into the database.")
else:
    # ------------------ SIDEBAR FILTERS ------------------
    st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/2/26/Spotify_logo_with_text.svg", width=180)
    st.sidebar.markdown("### 🔍 Filter Tracks")
    
    # Track & Artist Search
    search_query = st.sidebar.text_input("Search Track or Artist", "").strip()
    
    # Genre Multi-select
    genres = sorted(df["track_genre"].unique())
    selected_genres = st.sidebar.multiselect("Select Genres", genres, default=[])
    
    # Popularity Range Slider
    min_pop, max_pop = int(df["popularity"].min()), int(df["popularity"].max())
    popularity_range = st.sidebar.slider("Popularity Score", min_pop, max_pop, (0, 100))
    
    # Explicit Filter
    explicit_choice = st.sidebar.selectbox("Explicit Content", ["All", "Explicit Only", "Clean Only"])
    
    # Reset Filters button
    if st.sidebar.button("🔄 Clear All Filters"):
        st.rerun()

    # ------------------ DATA FILTERING LOGIC ------------------
    df_filtered = df.copy()
    
    if search_query:
        df_filtered = df_filtered[
            df_filtered["track_name"].str.contains(search_query, case=False, na=False) |
            df_filtered["artists"].str.contains(search_query, case=False, na=False)
        ]
        
    if selected_genres:
        df_filtered = df_filtered[df_filtered["track_genre"].isin(selected_genres)]
        
    df_filtered = df_filtered[
        (df_filtered["popularity"] >= popularity_range[0]) & 
        (df_filtered["popularity"] <= popularity_range[1])
    ]
    
    if explicit_choice == "Explicit Only":
        df_filtered = df_filtered[df_filtered["explicit"] == True]
    elif explicit_choice == "Clean Only":
        df_filtered = df_filtered[df_filtered["explicit"] == False]

    # ------------------ HERO BANNER ------------------
    st.markdown("""
        <div class="hero-banner">
            <div class="hero-title">🎵 Spotify Tracks Insights</div>
            <div class="hero-subtitle">Interactive analytics, trends, and audio features explorer for your ETL pipeline data.</div>
        </div>
    """, unsafe_allow_html=True)

    # ------------------ METRICS ROW ------------------
    col1, col2, col3, col4 = st.columns(4)
    
    total_tracks = len(df_filtered)
    avg_popularity = df_filtered["popularity"].mean() if total_tracks > 0 else 0
    avg_danceability = df_filtered["danceability"].mean() if total_tracks > 0 else 0
    avg_energy = df_filtered["energy"].mean() if total_tracks > 0 else 0
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Total Tracks</div>
                <div class="metric-value">{total_tracks:,}</div>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Avg Popularity</div>
                <div class="metric-value">{avg_popularity:.1f}</div>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Avg Danceability</div>
                <div class="metric-value">{avg_danceability:.2f}</div>
            </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Avg Energy</div>
                <div class="metric-value">{avg_energy:.2f}</div>
            </div>
        """, unsafe_allow_html=True)

    if total_tracks == 0:
        st.info("No tracks match your current filters. Please adjust your sidebar settings.")
    else:
        # ------------------ PLOTS & CHARTS ------------------
        st.markdown('<div class="section-header">📊 Visual Insights</div>', unsafe_allow_html=True)
        
        plot_col1, plot_col2 = st.columns([1, 1])
        
        with plot_col1:
            st.markdown("### 🕸️ Audio Feature Signature (Radar)")
            # Compute averages of audio attributes
            attributes = ["danceability", "energy", "valence", "acousticness", "instrumentalness", "liveness"]
            avg_filtered = [df_filtered[attr].mean() for attr in attributes]
            avg_global = [df[attr].mean() for attr in attributes]
            
            fig_radar = go.Figure()
            
            fig_radar.add_trace(go.Scatterpolar(
                r=avg_filtered,
                theta=[a.capitalize() for a in attributes],
                fill='toself',
                name='Filtered Tracks',
                fillcolor='rgba(29, 185, 84, 0.4)',
                line=dict(color='#1DB954')
            ))
            
            fig_radar.add_trace(go.Scatterpolar(
                r=avg_global,
                theta=[a.capitalize() for a in attributes],
                fill='toself',
                name='Global Dataset Average',
                fillcolor='rgba(255, 255, 255, 0.1)',
                line=dict(color='rgba(255, 255, 255, 0.5)', dash='dash')
            ))
            
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1]
                    )
                ),
                showlegend=True,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=40, r=40, t=20, b=20),
                height=350
            )
            st.plotly_chart(fig_radar, width="stretch")
            
        with plot_col2:
            st.markdown("### ⚡ Danceability vs. Energy")
            # Limit points to plot for performance (max 1000)
            df_plot_scatter = df_filtered.sample(n=min(1000, len(df_filtered)), random_state=42)
            
            fig_scatter = px.scatter(
                df_plot_scatter,
                x="danceability",
                y="energy",
                color="popularity",
                hover_data=["track_name", "artists", "track_genre"],
                color_continuous_scale=["#15331E", "#1DB954", "#2EFA6F"],
                labels={"danceability": "Danceability", "energy": "Energy", "popularity": "Popularity"}
            )
            
            fig_scatter.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=20, r=20, t=20, b=20),
                height=350,
                coloraxis_colorbar=dict(title="Popularity")
            )
            st.plotly_chart(fig_scatter, width="stretch")
            
        # Top Artists Chart (Full width)
        st.markdown("### 🎙️ Top 10 Most Popular Artists in Selection")
        # Group by artist, calculate average popularity, and sort
        df_artists = df_filtered.groupby("artists")["popularity"].mean().reset_index()
        df_artists = df_artists.sort_values(by="popularity", ascending=False).head(10)
        
        fig_artists = px.bar(
            df_artists,
            x="popularity",
            y="artists",
            orientation="h",
            color="popularity",
            color_continuous_scale=["#15331E", "#1DB954"],
            labels={"popularity": "Average Popularity", "artists": "Artist"}
        )
        
        fig_artists.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=20, r=20, t=20, b=20),
            height=300,
            yaxis={'categoryorder': 'total ascending'},
            showlegend=False
        )
        st.plotly_chart(fig_artists, width="stretch")

        # ------------------ DATA TABLE EXPLORER ------------------
        st.markdown('<div class="section-header">🔍 Data Table Explorer</div>', unsafe_allow_html=True)
        
        # Display selected columns in a clean datatable
        display_cols = ["track_name", "artists", "album_name", "popularity", "duration_ms", "explicit", "track_genre"]
        df_display = df_filtered[display_cols].copy()
        
        # Clean up column formats for display
        df_display["duration_ms"] = (df_display["duration_ms"] / 60000.0).round(2)
        df_display = df_display.rename(columns={"duration_ms": "Duration (Mins)"})
        
        st.dataframe(
            df_display,
            column_config={
                "track_name": "Track Name",
                "artists": "Artists",
                "album_name": "Album",
                "popularity": st.column_config.ProgressColumn(
                    "Popularity",
                    help="Track Popularity on Spotify",
                    format="%d",
                    min_value=0,
                    max_value=100
                ),
                "Duration (Mins)": "Duration (m)",
                "explicit": "Explicit",
                "track_genre": "Genre"
            },
            hide_index=True,
            width="stretch"
        )
