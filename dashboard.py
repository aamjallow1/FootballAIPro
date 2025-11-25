"""
Autonomous Dashboard Module for Football Prediction System

This module provides a self-contained interactive dashboard that works without external dependencies,
using only locally generated synthetic data and predictions.
"""

import streamlit as st
import pandas as pd
import sqlite3
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
from typing import Dict, Any

# Import autonomous system components
try:
    from .data_generator import SyntheticDataGenerator
    from .prediction_engine import AutonomousPredictionEngine
    from .accuracy_verifier import AutonomousAccuracyVerifier
except ImportError:
    # Fallback for direct import
    from autonomous_system.data_generator import SyntheticDataGenerator
    from autonomous_system.prediction_engine import AutonomousPredictionEngine
    from autonomous_system.accuracy_verifier import AutonomousAccuracyVerifier


class AutonomousDashboard:
    """
    Self-contained dashboard that generates its own data and predictions.
    No external API dependencies required.
    """
    
    def __init__(self, data_dir: str = "data/autonomous"):
        self.data_dir = data_dir
        self.db_path = os.path.join(data_dir, "autonomous_football.db")
        self.generator = SyntheticDataGenerator()
        self.prediction_engine = AutonomousPredictionEngine(data_dir)
        self.accuracy_verifier = AutonomousAccuracyVerifier(data_dir)
        
        # Ensure data directory exists
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialize data if not exists
        self._initialize_autonomous_data()
    
    def _initialize_autonomous_data(self):
        """Initialize autonomous data if it doesn't exist."""
        if not os.path.exists(self.db_path):
            print("Initializing autonomous football data...")
            self.generator.generate_autonomous_data()
            
            # Train initial models
            print("Training initial prediction models...")
            self.prediction_engine.train_models()
    
    def _get_dashboard_data(self) -> Dict[str, Any]:
        """Get all data needed for the dashboard."""
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Get upcoming matches
            upcoming_query = """
                SELECT home_team, away_team, match_date, league, season
                FROM upcoming_matches 
                WHERE match_date >= date('now')
                ORDER BY match_date LIMIT 20
            """
            upcoming_df = pd.read_sql_query(upcoming_query, conn)
            
            # Get historical matches
            historical_query = """
                SELECT home_team, away_team, match_date, home_goals, away_goals,
                       home_win_prob, draw_prob, away_win_prob, actual_outcome
                FROM historical_matches 
                WHERE match_date >= date('now', '-30 days')
                ORDER BY match_date DESC LIMIT 100
            """
            historical_df = pd.read_sql_query(historical_query, conn)
            
            # Get team statistics
            teams_query = """
                SELECT team_name, matches_played, wins, draws, losses,
                       goals_for, goals_against, points, form_last_5
                FROM team_statistics
                ORDER BY points DESC LIMIT 20
            """
            teams_df = pd.read_sql_query(teams_query, conn)
            
            # Get prediction accuracy metrics
            accuracy_query = """
                SELECT date, model_type, accuracy, precision, recall, f1_score,
                       total_predictions, correct_predictions
                FROM accuracy_metrics
                WHERE date >= date('now', '-30 days')
                ORDER BY date DESC LIMIT 100
            """
            accuracy_df = pd.read_sql_query(accuracy_query, conn)
            
            return {
                'upcoming_matches': upcoming_df,
                'historical_matches': historical_df,
                'team_statistics': teams_df,
                'accuracy_metrics': accuracy_df
            }
            
        finally:
            conn.close()
    
    def _generate_predictions_for_upcoming(self) -> pd.DataFrame:
        """Generate predictions for upcoming matches."""
        data = self._get_dashboard_data()
        upcoming = data['upcoming_matches']
        
        predictions = []
        for _, match in upcoming.head(10).iterrows():
            pred = self.prediction_engine.predict_match(
                match['home_team'], 
                match['away_team']
            )
            predictions.append({
                'home_team': match['home_team'],
                'away_team': match['away_team'],
                'match_date': match['match_date'],
                'home_win_prob': pred['home_win_prob'],
                'draw_prob': pred['draw_prob'],
                'away_win_prob': pred['away_win_prob'],
                'predicted_outcome': pred['predicted_outcome'],
                'confidence': pred['confidence']
            })
        
        return pd.DataFrame(predictions)
    
    def _create_team_form_chart(self, data: pd.DataFrame) -> go.Figure:
        """Create team form visualization."""
        fig = go.Figure()
        
        # Top 10 teams by points
        top_teams = data['team_statistics'].head(10)
        
        fig.add_trace(go.Bar(
            x=top_teams['team_name'],
            y=top_teams['points'],
            name='Points',
            marker_color='lightblue'
        ))
        
        fig.add_trace(go.Scatter(
            x=top_teams['team_name'],
            y=top_teams['form_last_5'],
            name='Form (Last 5)',
            yaxis='y2',
            line=dict(color='red', width=3)
        ))
        
        fig.update_layout(
            title='Team Performance Overview',
            xaxis_title='Teams',
            yaxis_title='Points',
            yaxis2=dict(title='Form Rating', overlaying='y', side='right'),
            height=400,
            showlegend=True
        )
        
        return fig
    
    def _create_predictions_chart(self, predictions: pd.DataFrame) -> go.Figure:
        """Create predictions probability chart."""
        fig = go.Figure()
        
        matches = [f"{row['home_team']} vs {row['away_team']}" for _, row in predictions.iterrows()]
        
        fig.add_trace(go.Bar(
            name='Home Win',
            x=matches,
            y=predictions['home_win_prob'],
            marker_color='green'
        ))
        
        fig.add_trace(go.Bar(
            name='Draw',
            x=matches,
            y=predictions['draw_prob'],
            marker_color='gray'
        ))
        
        fig.add_trace(go.Bar(
            name='Away Win',
            x=matches,
            y=predictions['away_win_prob'],
            marker_color='red'
        ))
        
        fig.update_layout(
            title='Match Predictions (Next 10 Matches)',
            xaxis_title='Matches',
            yaxis_title='Probability',
            barmode='group',
            height=400,
            xaxis_tickangle=-45
        )
        
        return fig
    
    def _create_accuracy_trend_chart(self, accuracy_data: pd.DataFrame) -> go.Figure:
        """Create accuracy trend visualization."""
        if accuracy_data.empty:
            return go.Figure().add_annotation(text="No accuracy data available")
        
        fig = go.Figure()
        
        # Group by model type
        for model_type in accuracy_data['model_type'].unique():
            model_data = accuracy_data[accuracy_data['model_type'] == model_type]
            fig.add_trace(go.Scatter(
                x=model_data['date'],
                y=model_data['accuracy'],
                name=f'{model_type} Accuracy',
                mode='lines+markers'
            ))
        
        fig.update_layout(
            title='Model Accuracy Trends',
            xaxis_title='Date',
            yaxis_title='Accuracy (%)',
            height=400,
            showlegend=True
        )
        
        return fig
    
    def _create_match_outcomes_pie(self, historical_data: pd.DataFrame) -> go.Figure:
        """Create match outcomes pie chart."""
        if historical_data.empty or 'actual_outcome' not in historical_data.columns:
            return go.Figure().add_annotation(text="No historical data available")
        
        outcomes = historical_data['actual_outcome'].value_counts()
        
        fig = go.Figure(data=[go.Pie(
            labels=outcomes.index,
            values=outcomes.values,
            hole=0.3,
            marker_colors=['red', 'gray', 'green']
        )])
        
        fig.update_layout(
            title='Recent Match Outcomes Distribution',
            height=400
        )
        
        return fig
    
    def render_dashboard(self):
        """Render the complete autonomous dashboard."""
        st.set_page_config(
            page_title="Autonomous Football Prediction System",
            page_icon="⚽",
            layout="wide"
        )
        
        st.title("🏆 Autonomous Football Prediction System")
        st.markdown("---")
        
        # Sidebar
        with st.sidebar:
            st.header("System Status")
            
            # Data freshness indicator
            if os.path.exists(self.db_path):
                file_age = datetime.now() - datetime.fromtimestamp(os.path.getmtime(self.db_path))
                if file_age < timedelta(hours=1):
                    st.success("Data: Fresh")
                elif file_age < timedelta(hours=6):
                    st.warning(f"Data: {file_age.total_seconds() / 3600:.1f} hours old")
                else:
                    st.error(f"Data: {file_age.total_seconds() / 3600:.1f} hours old")
            
            # Model status
            model_path = os.path.join(self.data_dir, "models", "ensemble_model.pkl")
            if os.path.exists(model_path):
                st.success("Models: Trained")
            else:
                st.error("Models: Not trained")
            
            st.markdown("---")
            
            # Refresh controls
            if st.button("🔄 Refresh Data"):
                with st.spinner("Regenerating data..."):
                    self.generator.generate_autonomous_data()
                    self.prediction_engine.train_models()
                st.success("Data refreshed!")
                st.rerun()
            
            if st.button("📊 Generate Predictions"):
                with st.spinner("Generating predictions..."):
                    predictions = self._generate_predictions_for_upcoming()
                    # Save predictions to database
                    conn = sqlite3.connect(self.db_path)
                    predictions.to_sql('latest_predictions', conn, if_exists='replace', index=False)
                    conn.close()
                st.success("Predictions generated!")
                st.rerun()
        
        # Main content
        try:
            # Load dashboard data
            data = self._get_dashboard_data()
            
            # Generate predictions for upcoming matches
            predictions = self._generate_predictions_for_upcoming()
            
            # Key metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                total_matches = len(data['historical_matches'])
                st.metric("Total Matches (30 days)", total_matches)
            
            with col2:
                if not data['accuracy_metrics'].empty:
                    latest_accuracy = data['accuracy_metrics']['accuracy'].iloc[0]
                    st.metric("Latest Accuracy", f"{latest_accuracy:.1f}%")
                else:
                    st.metric("Latest Accuracy", "N/A")
            
            with col3:
                upcoming_count = len(data['upcoming_matches'])
                st.metric("Upcoming Matches", upcoming_count)
            
            with col4:
                team_count = len(data['team_statistics'])
                st.metric("Active Teams", team_count)
            
            st.markdown("---")
            
            # Charts row 1
            col1, col2 = st.columns(2)
            
            with col1:
                if not data['team_statistics'].empty:
                    fig_teams = self._create_team_form_chart(data)
                    st.plotly_chart(fig_teams, use_container_width=True)
                else:
                    st.info("No team statistics available")
            
            with col2:
                if not predictions.empty:
                    fig_predictions = self._create_predictions_chart(predictions)
                    st.plotly_chart(fig_predictions, use_container_width=True)
                else:
                    st.info("No predictions available")
            
            # Charts row 2
            col1, col2 = st.columns(2)
            
            with col1:
                if not data['accuracy_metrics'].empty:
                    fig_accuracy = self._create_accuracy_trend_chart(data['accuracy_metrics'])
                    st.plotly_chart(fig_accuracy, use_container_width=True)
                else:
                    st.info("No accuracy metrics available")
            
            with col2:
                if not data['historical_matches'].empty:
                    fig_outcomes = self._create_match_outcomes_pie(data['historical_matches'])
                    st.plotly_chart(fig_outcomes, use_container_width=True)
                else:
                    st.info("No historical match data available")
            
            # Detailed tables
            st.markdown("---")
            
            tab1, tab2, tab3 = st.tabs(["📅 Upcoming Matches", "📊 Predictions", "📈 Team Statistics"])
            
            with tab1:
                if not data['upcoming_matches'].empty:
                    st.dataframe(data['upcoming_matches'], use_container_width=True)
                else:
                    st.info("No upcoming matches")
            
            with tab2:
                if not predictions.empty:
                    st.dataframe(predictions, use_container_width=True)
                else:
                    st.info("No predictions generated")
            
            with tab3:
                if not data['team_statistics'].empty:
                    st.dataframe(data['team_statistics'], use_container_width=True)
                else:
                    st.info("No team statistics")
            
            # Footer
            st.markdown("---")
            st.caption(f"System running autonomously • Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
        except Exception as e:
            st.error(f"Error loading dashboard data: {str(e)}")
            st.info("Try refreshing the data using the sidebar controls.")


def main():
    """Main function to run the autonomous dashboard."""
    dashboard = AutonomousDashboard()
    dashboard.render_dashboard()


if __name__ == "__main__":
    main()