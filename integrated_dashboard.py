import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
# Assuming imports for workflows and prediction_engine if needed
# from workflows import *
# from prediction_engine import *

class IntegratedDashboard:
    def __init__(self, db_path='football_data.db'):
        self.db_path = db_path
        self.init_db()

    def run(self):
        st.title("FootballAI Dashboard")
        st.markdown("""
        <style>
            .stTabs [data-baseweb="tab-list"] {
                gap: 24px;
            }
            .stTabs [data-baseweb="tab"] {
                height: 50px;
                white-space: pre-wrap;
                background-color: #F0F2F6;
                border-radius: 4px 4px 0 0;
                color: #262730;
            }
            .stTabs [aria-selected="true"] [data-baseweb="tab"] {
                background-color: #FFFFFF;
            }
            tr:hover {
                background-color: yellow;
            }
        </style>
        """, unsafe_allow_html=True)

        tabs = st.tabs(["Upcoming Fixtures", "Historical Data", "Player Stats", "Team Analysis", "Prediction Models", "System Health", "Predictions"])

        with tabs[0]:
            st.header("Match Tile")
            st.subheader("Upcoming Fixtures")
            conn = sqlite3.connect(self.db_path)
            today = datetime.now().strftime('%Y-%m-%d')\nmin_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')\nmax_date = (datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d')\nupcoming = pd.read_sql_query(f\"SELECT * FROM upcoming_matches WHERE date BETWEEN '{min_date}' AND '{max_date}'\", conn)
            conn.close()
            if not upcoming.empty:
                st.dataframe(upcoming)
            else:
                st.info("No upcoming matches available.")

        # Placeholder for other tabs
        with tabs[6]:
            st.header("Predictions")
            st.subheader("Match Predictions")
            conn = sqlite3.connect(self.db_path)
            predictions = pd.read_sql_query("SELECT * FROM predictions", conn)
            conn.close()
            st.dataframe(predictions.style.set_table_styles([{'selector': 'tr:hover', 'props': [('background-color', 'yellow')]}]))

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS upcoming_matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                home_team TEXT,
                away_team TEXT,
                competition TEXT
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                match_id INTEGER,
                predicted_winner TEXT,
                confidence REAL
            )
        ''')
        conn.commit()
        conn.close()

    # Add System Health tab or others as needed

if __name__ == "__main__":
    dashboard = IntegratedDashboard()
    dashboard.run()
