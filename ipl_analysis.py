import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set Plotting Style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

# Paths
DATA_DIR = r"C:\Users\nagam\Downloads\data"
OUTPUT_DIR = r"c:\Users\nagam\OneDrive\Desktop\data\plots"

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# 1. Load Data
matches = pd.read_csv(os.path.join(DATA_DIR, "matches.csv"))
deliveries = pd.read_csv(os.path.join(DATA_DIR, "deliveries.csv"))

print(f"Data Loaded: {len(matches)} matches, {len(deliveries)} ball-by-ball records.")

# 2. Data Cleaning
# Standardize Team Names
team_map = {
    'Delhi Daredevils': 'Delhi Capitals',
    'Kings XI Punjab': 'Punjab Kings',
    'Rising Pune Supergiants': 'Rising Pune Supergiant',
    'Deccan Chargers': 'Sunrisers Hyderabad' # Historically linked, or keep separate? Usually keep separate.
}
# Keeping it simple for now, standardizing only name changes of the same franchise
same_franchise_map = {
    'Delhi Daredevils': 'Delhi Capitals',
    'Kings XI Punjab': 'Punjab Kings',
    'Rising Pune Supergiants': 'Rising Pune Supergiant'
}
matches.replace(same_franchise_map, inplace=True)
deliveries.replace(same_franchise_map, inplace=True)

# 3. Team Win Analysis
wins = matches['winner'].value_counts()
plt.figure(figsize=(12, 8))
sns.barplot(y=wins.index, x=wins.values, palette="viridis")
plt.title("Total Match Wins by Team (2008-2024)")
plt.xlabel("Number of Wins")
plt.ylabel("Team")
plt.savefig(os.path.join(OUTPUT_DIR, "team_wins.png"))
plt.close()

# 4. Toss Impact
toss_match_winner = matches[matches['toss_winner'] == matches['winner']]
toss_impact_pct = (len(toss_match_winner) / len(matches)) * 100

plt.figure(figsize=(8, 8))
plt.pie([toss_impact_pct, 100 - toss_impact_pct], 
        labels=['Wins (Toss + Match)', 'Loss (Won Toss, Lost Match)'], 
        autopct='%1.1f%%', colors=['#4CAF50', '#F44336'], startangle=140)
plt.title("Correlation between Toss Win and Match Win")
plt.savefig(os.path.join(OUTPUT_DIR, "toss_impact.png"))
plt.close()

# 5. Best Batsmen Analysis (Strike Rate & Runs)
# Group by batter
batter_stats = deliveries.groupby('batter').agg({
    'batsman_runs': 'sum',
    'match_id': 'nunique'
}).rename(columns={'batsman_runs': 'total_runs', 'match_id': 'matches_played'})

# Calculate balls faced (excluding extras if you want pure SR, or just count rows)
# Usually balls faced = deliveries excluding wides
balls_faced = deliveries[deliveries['extras_type'] != 'wides'].groupby('batter').size()
batter_stats['balls_faced'] = balls_faced
batter_stats['strike_rate'] = (batter_stats['total_runs'] / batter_stats['balls_faced']) * 100

# Filter for top scorers (e.g., > 2000 runs)
top_batters = batter_stats[batter_stats['total_runs'] > 2000].sort_values(by='strike_rate', ascending=False)

plt.figure(figsize=(12, 8))
sns.scatterplot(data=top_batters, x='total_runs', y='strike_rate', size='matches_played', hue='strike_rate', palette='flare', sizes=(50, 500))
for i, txt in enumerate(top_batters.index[:15]): # Label top 15 by SR
    plt.annotate(txt, (top_batters.total_runs.iloc[i], top_batters.strike_rate.iloc[i]), fontsize=9)
plt.title("Strike Rate vs Total Runs (Min 2000 Runs)")
plt.savefig(os.path.join(OUTPUT_DIR, "batter_performance.png"))
plt.close()

# 6. Stadium-wise Trends
# Top 10 Stadiums
top_venues = matches['venue'].value_counts().head(10).index
venue_data = matches[matches['venue'].isin(top_venues)]

plt.figure(figsize=(12, 8))
sns.countplot(data=venue_data, y='venue', hue='toss_decision', palette='Set2')
plt.title("Toss Decision Trends in Top 10 Stadiums")
plt.savefig(os.path.join(OUTPUT_DIR, "stadium_trends.png"))
plt.close()

print(f"Analysis Complete. Plots saved to: {OUTPUT_DIR}")
