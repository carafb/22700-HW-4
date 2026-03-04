import streamlit as st
import pandas as pd

@st.cache_data
def load_df():
    df_1 = pd.read_csv("data/PL-season-2324.csv")
    df_2 = pd.read_csv("data/PL-season-2425.csv")
    df_1["Season"] = "2023-2024"
    df_2["Season"] = "2024-2025"
    df = pd.concat([df_1, df_2], ignore_index=True)
    df['Home_Goal_Diff'] = df['FTHG'] - df['FTAG']
    df['Away_Goal_Diff'] = df['FTAG'] - df['FTHG'] 
    df['Home_Result'] = df['FTR'].apply(lambda x: 'Win' if x == 'H' else ('Draw' if x == 'D' else 'Loss'))
    df['Away_Result'] = df['FTR'].apply(lambda x: 'Win' if x == 'A' else ('Draw' if x == 'D' else 'Loss'))
    df['Home_Points'] = df['Home_Result'].map({'Win': 3, 'Draw': 1, 'Loss': 0})
    df['Away_Points'] = df['Away_Result'].map({'Win': 3, 'Draw': 1, 'Loss': 0})
    df['Total_Goals'] = df['FTHG'] + df['FTAG']
    return df

df = load_df()

@st.cache_data
def get_home_stats(df):
    home_stats = df.groupby(['HomeTeam', 'Season']).agg({
        'Home_Points': 'sum',
        'FTHG': 'sum',
        'FTAG': 'sum',
        'HS': 'mean',
        'HST': 'mean',
        'HC': 'mean',
        'HF': 'mean',
        'HY': 'sum',
        'HR': 'sum'
    }).reset_index()
    home_stats.columns = ['Team', 'Season', 'Home_Points', 'Home_Goals_Scored', 'Home_Goals_Conceded', 
                          'Home_Avg_Shots', 'Home_Avg_SOT', 'Home_Avg_Corners', 'Home_Avg_Fouls',
                          'Home_Yellow_Cards', 'Home_Red_Cards']
    home_stats['Home_Goal_Diff'] = home_stats['Home_Goals_Scored'] - home_stats['Home_Goals_Conceded']
    return home_stats

@st.cache_data
def get_away_stats(df):
    away_stats = df.groupby(['AwayTeam', 'Season']).agg({
        'Away_Points': 'sum',
        'FTAG': 'sum',
        'FTHG': 'sum',
        'AS': 'mean',
        'AST': 'mean',
        'AC': 'mean',
        'AF': 'mean',
        'AY': 'sum',
        'AR': 'sum'
    }).reset_index()
    away_stats.columns = ['Team', 'Season', 'Away_Points', 'Away_Goals_Scored', 'Away_Goals_Conceded',
                          'Away_Avg_Shots', 'Away_Avg_SOT', 'Away_Avg_Corners', 'Away_Avg_Fouls',
                          'Away_Yellow_Cards', 'Away_Red_Cards']
    away_stats['Away_Goal_Diff'] = away_stats['Away_Goals_Scored'] - away_stats['Away_Goals_Conceded']
    return away_stats

home_stats = get_home_stats(df)
away_stats = get_away_stats(df)

@st.cache_data
def merge_stats(home, away):
    merged = pd.merge(home, away, on=['Team', 'Season'], how='outer').fillna(0)
    merged['Total_Points'] = merged['Home_Points'] + merged['Away_Points']
    merged['Total_Goals_Scored'] = merged['Home_Goals_Scored'] + merged['Away_Goals_Scored']
    merged['Total_Goals_Conceded'] = merged['Home_Goals_Conceded'] + merged['Away_Goals_Conceded']
    merged['Goal Difference'] = merged['Total_Goals_Scored'] - merged['Total_Goals_Conceded']
    merged['Position'] = merged.groupby('Season').cumcount() + 1
    return merged

final_stats = merge_stats(home_stats, away_stats)