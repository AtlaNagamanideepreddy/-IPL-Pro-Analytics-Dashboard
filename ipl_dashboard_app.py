import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# Page Config
st.set_page_config(page_title="Pro IPL Analytics", layout="wide", page_icon="🏏")

# --- CUSTOM CSS FOR PREMIUM LOOK ---
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stMetric { background-color: #1e2130; border-radius: 10px; padding: 15px; border: 1px solid #3d446d; }
    .stHeader { color: #00d2ff; }
    </style>
""", unsafe_allow_html=True)

# --- LOAD DATA ---
@st.cache_data
def load_data():
    # Adjust paths - prioritizing the current folder or Downloads
    DATA_PATH = r"C:\Users\nagam\Downloads\data"
    
    try:
        matches = pd.read_csv(os.path.join(DATA_PATH, "matches.csv"))
        deliveries = pd.read_csv(os.path.join(DATA_PATH, "deliveries.csv"))
    except:
        # Fallback if the path is slightly different
        st.error("Dataset not found! Please ensure matches.csv and deliveries.csv are in 'C:\\Users\\nagam\\Downloads\\data'")
        return None, None

    # Cleaning
    same_franchise_map = {
        'Delhi Daredevils': 'Delhi Capitals',
        'Kings XI Punjab': 'Punjab Kings',
        'Rising Pune Supergiants': 'Rising Pune Supergiant'
    }
    matches.replace(same_franchise_map, inplace=True)
    deliveries.replace(same_franchise_map, inplace=True)
    return matches, deliveries

matches, deliveries = load_data()

if matches is not None:
    # --- SIDEBAR ---
    st.sidebar.image("https://upload.wikimedia.org/wikipedia/en/thumb/8/84/Indian_Premier_League_Official_Logo.svg/1200px-Indian_Premier_League_Official_Logo.svg.png", width=100)
    st.sidebar.title("Filters")
    selected_season = st.sidebar.selectbox("📅 Select Season", ["All Time"] + sorted(list(matches['season'].unique()), reverse=True))

    # --- FILTERING LOGIC ---
    if selected_season != "All Time":
        filtered_matches = matches[matches['season'] == selected_season]
        match_ids = filtered_matches['id'].unique()
        filtered_deliveries = deliveries[deliveries['match_id'].isin(match_ids)]
    else:
        filtered_matches = matches
        filtered_deliveries = deliveries

    # --- HEADER ---
    st.title("🏹 IPL Pro Analytics Dashboard")
    st.markdown(f"**Season View:** `{selected_season}` | **Total Records:** `{len(filtered_deliveries):,}` balls analyzed.")

    # --- METRICS ---
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Matches", len(filtered_matches))
    m2.metric("Total Runs", f"{filtered_deliveries['total_runs'].sum():,}")
    m3.metric("Total Wickets", f"{filtered_deliveries['is_wicket'].sum():,}")
    m4.metric("Avg Score", round(filtered_deliveries.groupby('match_id')['total_runs'].sum().mean(), 1))

    # --- TABS FOR DIFFERENT ANALYSIS ---
    tab1, tab2, tab3 = st.tabs(["🏆 Team Analysis", "🏏 Player Stats", "🆚 Team vs Team"])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Wins by Team")
            wins = filtered_matches['winner'].value_counts()
            fig, ax = plt.subplots(figsize=(10, 6))
            sns.barplot(y=wins.index, x=wins.values, palette="plasma", ax=ax)
            st.pyplot(fig)
        with c2:
            st.subheader("Toss Impact")
            toss_wins = filtered_matches[filtered_matches['toss_winner'] == filtered_matches['winner']]
            pct = (len(toss_wins)/len(filtered_matches))*100
            fig, ax = plt.subplots(figsize=(6,6))
            ax.pie([pct, 100-pct], labels=['Won Toss & Match', 'Lost Match'], autopct='%1.1f%%', colors=['#4CAF50', '#FF5722'], startangle=90)
            st.pyplot(fig)

    with tab2:
        st.subheader("Top Performers")
        col_b, col_w = st.columns(2)
        
        with col_b:
            st.markdown("#### 🔥 Best Batsmen (Runs)")
            batsmen = filtered_deliveries.groupby('batter')['batsman_runs'].sum().sort_values(ascending=False).head(10)
            st.table(batsmen)
        
        with col_w:
            st.markdown("#### 🎯 Leading Wicket Takers")
            # Filter for bowler wickets (exclude run outs)
            valid_wickets = ['caught', 'bowled', 'lbw', 'stumped', 'caught and bowled', 'hit wicket']
            wickets = filtered_deliveries[filtered_deliveries['dismissal_kind'].isin(valid_wickets)].groupby('bowler').size().sort_values(ascending=False).head(10)
            st.table(wickets.rename("Wickets"))

    with tab3:
        st.subheader("Head-to-Head Comparison")
        teams = sorted(matches['team1'].unique())
        t1 = st.selectbox("Select Team 1", teams, index=0)
        t2 = st.selectbox("Select Team 2", teams, index=1)
        
        if t1 == t2:
            st.warning("Please select two different teams.")
        else:
            h2h = matches[((matches['team1'] == t1) & (matches['team2'] == t2)) | ((matches['team1'] == t2) & (matches['team2'] == t1))]
            st.markdown(f"Total meetings: **{len(h2h)}**")
            h2h_wins = h2h['winner'].value_counts()
            if not h2h_wins.empty:
                fig, ax = plt.subplots(figsize=(8, 4))
                sns.barplot(x=h2h_wins.index, y=h2h_wins.values, palette="cool")
                st.pyplot(fig)
            else:
                st.write("No matches found between these teams.")

    st.markdown("---")
    st.info("💡 **Tip:** Use the sidebar to change the season and see how team fortunes changed over time!")
