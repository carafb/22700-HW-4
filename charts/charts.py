import altair as alt
import pandas as pd


def interactive(df):
    if 'Team' not in df.columns or df['Team'].isnull().any():
        raise ValueError("The DataFrame must contain a 'Team' column with non-null values.")

    team_select = alt.param(
        name='team_select',
        bind=alt.binding_select(options=['All'] + sorted(df['Team'].unique()), name='Team: '),
        value='All'
    )
    season_select = alt.param(
        name='season_select',
        bind=alt.binding_select(options=['All', '2023-2024', '2024-2025'], name='Season: '),
        value='All'
    )

    team_filter = "team_select === 'All' || datum.Team === team_select"
    season_filter = "season_select === 'All' || datum.Season === season_select"

    bump_chart = alt.Chart(df).mark_line(point=True).encode(
        x=alt.X('Season:N', title='Season'),
        y=alt.Y('Position:Q', title='League Position', sort='descending'),
        color=alt.condition(
            team_filter,
            alt.Color('Team:N', legend=None),
            alt.value('lightgray')
        ),
        opacity=alt.condition(
            team_filter,
            alt.value(1),
            alt.value(0.2)
        ),
        tooltip=['Team:N', 'Season:N', 'Position:Q', 'Total_Points:Q']
    ).add_params(team_select, season_select
    ).transform_filter(season_filter
    ).properties(
        width=400, height=400, title='League Position by Season'
    )

    points_chart = alt.Chart(df).mark_circle(size=100).encode(
        x=alt.X('Season:N', title='Season'),
        y=alt.Y('Total_Points:Q', title='Total Points'),
        color=alt.condition(
            team_filter,
            alt.Color('Team:N', legend=None),
            alt.value('lightgray')
        ),
        opacity=alt.condition(
            team_filter,
            alt.value(1),
            alt.value(0.2)
        ),
        tooltip=['Team:N', 'Season:N', 'Position:Q', 'Total_Points:Q', 'Position']
    ).transform_filter(season_filter
    ).properties(width=400, height=400, title='Points by Season')



    home_away_compare = df.copy()
    home_away_compare['Home_PPG'] = home_away_compare['Home_Points'] / 19 
    home_away_compare['Away_PPG'] = home_away_compare['Away_Points'] / 19
    home_away_compare['Home_Advantage'] = home_away_compare['Home_PPG'] - home_away_compare['Away_PPG']
    home_away_scatter = alt.Chart(home_away_compare).mark_circle(size=100).encode(
        x=alt.X('Home_PPG:Q', title='Home Points Per Game'),
        y=alt.Y('Away_PPG:Q', title='Away Points Per Game'),
        color=alt.condition(
            team_filter,
            alt.Color('Team:N', legend=None),
            alt.value('lightgray')
        ),
        opacity=alt.condition(
            team_filter,
            alt.value(1),
            alt.value(0.2)
        ),
        tooltip=['Team:N', 'Season:N', 'Home_PPG:Q', 'Away_PPG:Q', 'Home_Advantage:Q', 'Position']
    ).transform_filter(season_filter
    ).properties(width=400, height=400, title='Home vs Away Performance')

    min_val = min(home_away_compare['Home_PPG'].min(), home_away_compare['Away_PPG'].min())
    max_val = max(home_away_compare['Home_PPG'].max(), home_away_compare['Away_PPG'].max())
    line = alt.Chart(pd.DataFrame({'x': [min_val, max_val], 'y': [min_val, max_val]})).mark_line(
        color='red', strokeDash=[5, 5]
    ).encode(x='x:Q', y='y:Q')

    home_away_diff = alt.Chart(home_away_compare).mark_bar().encode(
        x=alt.X('Team:N', sort='-y'),
        y=alt.Y('Home_Advantage:Q', title='Home Advantage (PPG)'),
        color=alt.condition(
            team_filter,
            alt.Color('Team:N', legend=None),
            alt.value('lightgray')
        ),
        opacity=alt.condition(
            team_filter,
            alt.value(1),
            alt.value(0.2)
        ),
        tooltip=['Team:N', 'Season:N', 'Home_Advantage:Q', 'Position']
    ).transform_filter(season_filter
    ).properties(width=400, height=400, title='Home Advantage by Team')

    base = alt.Chart(df).mark_bar().encode(
        x=alt.X('Team:N', sort='-y'),
        y='Home_Points:Q',
        color=alt.condition(
            team_filter,
            alt.Color('Team:N', legend=None),
            alt.value('lightgray')
        ),
        opacity=alt.condition(
            team_filter,
            alt.value(1),
            alt.value(0.2)
        ),
        tooltip=['Team', 'Season', 'Home_Points', 'Position']
    ).add_selection(
        team_select
    ).add_selection(
        season_select
    ).transform_filter(
        season_select
    )

    away_chart = alt.Chart(df).mark_bar().encode(
        x=alt.X('Team:N', sort='-y'),
        y='Away_Points:Q',
        color=alt.condition(
            team_filter,
            alt.Color('Team:N', legend=None),
            alt.value('lightgray')
        ),
        opacity=alt.condition(
            team_filter,
            alt.value(1),
            alt.value(0.2)
        ),
        tooltip=['Team', 'Season', 'Away_Points', 'Position']
    ).add_selection(
        team_select
    ).add_selection(
        season_select
    ).transform_filter(
        season_select
    )



    row_1 = alt.hconcat(bump_chart, points_chart).resolve_scale(color='independent')
    row_2 = alt.hconcat(home_away_scatter + line, home_away_diff).resolve_scale(color='independent')
    row_3  = alt.hconcat(base, away_chart).resolve_scale(color='independent')
    return alt.vconcat(row_1, row_2, row_3)