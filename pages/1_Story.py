import streamlit as st
import sys
sys.path.append(".")
from utils.io import final_stats
from charts.charts import interactive

df = final_stats

st.title("Does home field advantage determine success in the Premier League?")
st.markdown("""
The Premier League is one of the most competitive football leagues in the world. 
Over the last two seasons, we explore whether playing at home gives teams a 
decisive edge and which clubs seem to benefit the most.""")

st.header("The Standings Tell Only Half the Story")
st.write("""
At first glance, league position seems to separate the elite from the rest. 
But dig deeper and a more interesting pattern emerges around where points are won.
""")
st.header("Explore the Data")
st.altair_chart(interactive(df), use_container_width=True)

st.caption("""
**Takeaway:** Home advantage is real, but the teams that succeed away from home 
are often the ones that finish at the top.
""")
