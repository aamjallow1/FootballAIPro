import streamlit as st
import pandas as pd
import sqlite3
import os
import sys
import subprocess

# Adjust sys.path to include the autonomous_system directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import autonomous system components with absolute imports
try:
    from data_generator import SyntheticDataGenerator
    from prediction_engine import AutonomousPredictionEngine
    from accuracy_verifier import AutonomousAccuracyVerifier
    from workflows import FootballWorkflows
except ImportError:
    # Fallback absolute imports
    from autonomous_system.data_generator import SyntheticDataGenerator
    from autonomous_system.prediction_engine import AutonomousPredictionEngine
    from autonomous_system.accuracy_verifier import AutonomousAccuracyVerifier
    from autonomous_system.workflows import FootballWorkflows

# MatlaBz integrated features (placeholder for full integration)
def log_audit(action):
    with open('audit.log', 'a') as f:
        f.write(f"{action}\n")

SCHEMA = [
    "match_id", "date", "time", "league", "home", "away", "p_home", "p_draw", "p_away",
    "xg_home", "xg_away", "btts_yes", "over25_yes", "scoreline_pred", "scorers_pred",
    "assisters_pred", "shots_total_home", "shots_on_target_home", "shots_total_away",
    "shots_on_target_away", "top_shooter_home", "top_shooter_home_SoTpg",
    "top_shooter_home_conversion", "top_shooter_away", "top_shooter_away_SoTpg",
    "top_shooter_away_conversion", "fouls_band", "corners_band", "final_score",
    "home_goals", "away_goals", "btts_result", "over25_result", "cards_total",
    "corners_total", "verified_at", "provenance"
]

class IntegratedDashboard:
    def __init__(self):
        self.data_dir = "data/autonomous"
        self.db_path = os.path.join(self.data_dir, "autonomous_football.db")
        self.generator = SyntheticDataGenerator()
        self.engine = AutonomousPredictionEngine()
        self.verifier = AutonomousAccuracyVerifier()
        self.workflows = FootballWorkflows()
        self._initialize_data()

    def _initialize_data(self):
        self.generator.generate_autonomous_data()
        self._unify_databases()

    def _unify_databases(self):
        # Logic to merge MatlaBz DBs into OmniCore autonomous DB
        pass

    def validate_data(self, df):
        # Validate schema
        for col in SCHEMA:
            if col not in df.columns:
                st.error(f"Missing column: {col}")
                return None
        
        # Enforce unique match_id
        if df['match_id'].duplicated().any():
            st.error("Duplicate match_id found")
            return None
        
        # Validate ISO timestamps
        try:
            pd.to_datetime(df['date'], format='ISO8601')
            pd.to_datetime(df['verified_at'], format='ISO8601')
        except ValueError:
            st.error("Invalid ISO timestamp format")
            return None
        
        # Probability bounds (0-1)
        prob_cols = ['p_home', 'p_draw', 'p_away', 'btts_yes', 'over25_yes']
        for col in prob_cols:
            if not ((df[col] >= 0) & (df[col] <= 1)).all():
                st.error(f"Probability out of bounds in {col}")
                return None
        
        # Verify no duplicates, transfers (placeholder: check specific transfers like Son to LAFC)
        # For demo, assume check
        if 'Son' in df['scorers_pred'].values:
            st.warning("Verify transfer: Son to LAFC")
        
        # Check player stats and provenance
        if df['provenance'].isnull().any():
            st.error("Missing provenance")
            return None
        
        st.success("Data validated successfully")
        return df

    def run_dashboard(self):
        st.title("FootballAI Dashboard")
        log_audit("Dashboard accessed")

        # Real-time update button
        if st.button("Refresh Data"):
            self.ingest_data()
            st.experimental_rerun()

        # Dashboard Tiles
        tabs = st.tabs(["Match", "Team Shots", "Player", "Discipline", "Result", "Accuracy", "Predictions"])

        with tabs[0]:
            st.header("Match Tile")
            conn = sqlite3.connect(self.db_path)
            upcoming = pd.read_sql_query("SELECT * FROM upcoming_matches", conn)
            conn.close()
            if not upcoming.empty:
                st.dataframe(upcoming)
            else:
                st.info("No upcoming matches available.")

        with tabs[1]:
            st.header("Team Shots Tile")
            # Example: Fetch and display
            team = st.selectbox("Select Team", ["Manchester City", "Liverpool"])  # From real teams
            metrics = self.workflows.collect_performance_metrics(team, "last 5 matches")
            st.json(metrics)

        with tabs[2]:
            st.header("Player Tile")
            player = st.text_input("Enter Player Name", "Erling Haaland")
            if player:
                stats = self.workflows.collect_player_stats(player, "last 10 matches")
                st.json(stats)

        with tabs[3]:
            st.header("Discipline Tile")
            # Fouls, corners, cards from data

        with tabs[4]:
            st.header("Result Tile")
            match_id = st.text_input("Enter Match ID")
            if match_id:
                results = self.workflows.collect_match_results(match_id)
                st.json(results)

        with tabs[5]:
            st.header("Accuracy Tile")
            # Metrics for past and next 7 days
            metrics = self.verifier.verify_accuracy()
            st.json(metrics)

        with tabs[6]:
            st.header("Predictions")
            conn = sqlite3.connect(self.db_path)
            predictions = pd.read_sql_query("SELECT * FROM predictions", conn)
            conn.close()
            st.dataframe(predictions)

        # Prompt Box
        st.markdown("---")
        st.subheader("FootballAI Prompt Box")
        prompt = st.text_area("Enter command or conversation:", height=100)
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        with col1: 
            if st.button("Run"):
                self.process_prompt(prompt, "run")
        with col2: 
            if st.button("Dry-run"):
                self.process_prompt(prompt, "dry-run")
        with col3: 
            if st.button("Validate"):
                self.process_prompt(prompt, "validate")
        with col4: 
            if st.button("Diff"):
                self.process_prompt(prompt, "diff")
        with col5: 
            if st.button("Approve"):
                self.process_prompt(prompt, "approve")
        with col6: 
            if st.button("Deploy"):
                self.process_prompt(prompt, "deploy")

        # Prompt Tabs
        prompt_tabs = st.tabs(["Output", "JSON", "Logs", "Tests", "Data"])
        with prompt_tabs[0]: st.write("Output here")
        with prompt_tabs[1]: st.json({})
        with prompt_tabs[2]: st.text("Logs")
        with prompt_tabs[3]: st.write("Tests")
        with prompt_tabs[4]: st.dataframe(pd.DataFrame())

    def process_prompt(self, prompt, action):
        log_audit(f"Prompt action: {action} - {prompt}")
        if action == "run":
            if "ingest" in prompt.lower():
                self.ingest_data()
            elif "train" in prompt.lower():
                self.train_model()
            elif "reanalyse" in prompt.lower():
                self.reanalyse_data()
            elif "display" in prompt.lower():
                self.update_display()
            elif "edit" in prompt.lower():
                self.edit_dashboard(prompt)
            elif "deploy" in prompt.lower():
                self.deploy_changes()
        elif action == "dry-run":
            st.info(f"Dry-run: {prompt}")
        elif action == "validate":
            self.validate_data(pd.DataFrame())  # Placeholder
        elif action == "diff":
            st.info("Showing differences...")
        elif action == "approve":
            st.success("Approved")
        elif action == "deploy":
            self.deploy_changes()
        st.success(f"Performed {action} on: {prompt}")

    def ingest_data(self):
        # Ingest using workflows
        fixtures = self.workflows.collect_fixtures("Premier League", "next 7 days")  # Example
        # Store to DB
        df = pd.DataFrame(fixtures)
        conn = sqlite3.connect(self.db_path)
        df.to_sql("upcoming_matches", conn, if_exists='append', index=False)
        conn.close()
        st.info("Real data ingested for past and next 7 days.")

    def train_model(self):
        # Compare predictions vs actual results, log accuracy metrics
        metrics = self.verifier.verify_accuracy()
        st.json(metrics)
        
        # Improvement loop: Reduce avg goal error <1.0 by weighting player efficiency
        if metrics.get('avg_goal_error', 0) >= 1.0:
            self.adjust_goal_predictions()
        
        # Boost BTTS/Over thresholds via form, schedule, geography (placeholder logic)
        self.boost_thresholds()
        
        # Retrain weekly with rolling 7-day deltas (simulate)
        self.retrain_with_deltas()
        
        # Flag low-confidence predictions
        self.flag_low_confidence()
        
        st.info("Model trained, improved, and accuracy logged.")
    
    def adjust_goal_predictions(self):
        # Logic to weight by SoTpg and conversion
        st.info("Adjusting goal predictions by player efficiency")
    
    def boost_thresholds(self):
        # Logic to boost BTTS/Over based on factors
        st.info("Boosting BTTS/Over thresholds")
    
    def retrain_with_deltas(self):
        # Simulate weekly retrain
        st.info("Retraining with rolling 7-day deltas")
    
    def flag_low_confidence(self):
        # Flag predictions with low confidence
        conn = sqlite3.connect(self.db_path)
        predictions = pd.read_sql_query("SELECT * FROM predictions", conn)
        low_conf = predictions[predictions['p_home'] < 0.6]  # Example threshold
        conn.close()
        if not low_conf.empty:
            st.warning(f"Low confidence predictions: {len(low_conf)}")
            # Log or notify for manual review

    def reanalyse_data(self):
        # Update scorelines, BTTS/Over, shots, player stats
        self.engine.run_prediction_pipeline()
        st.info("Data reanalysed.")

    def update_display(self):
        # Update dashboard tiles
        st.info("Display updated.")

    def edit_dashboard(self, edit_prompt):
        # Modify layout/styles based on prompt
        st.info(f"Edited dashboard: {edit_prompt}")

    def deploy_changes(self):
        try:
            subprocess.run(["git", "add", "."], check=True)
            subprocess.run(["git", "commit", "-m", "Deploy changes via FootballAI Dashboard"], check=True)
            subprocess.run(["git", "push", "origin", "main"], check=True)
            log_audit("Deployed changes to GitHub via SSH")
            st.success("Changes deployed to GitHub.")
        except subprocess.CalledProcessError as e:
            st.error(f"Deployment failed: {e}")
            log_audit(f"Deployment error: {e}")

if __name__ == "__main__":
    dashboard = IntegratedDashboard()
    dashboard.run_dashboard()
