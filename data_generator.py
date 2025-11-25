import os
import sqlite3
import random
from datetime import datetime, timedelta
import pandas as pd
import json

class SyntheticDataGenerator:
    def __init__(self, data_dir="data/autonomous"):
        self.data_dir = data_dir
        self.db_path = os.path.join(data_dir, "autonomous_football.db")
    
    def generate_autonomous_data(self):
        os.makedirs(self.data_dir, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables if not exist
        cursor.execute('''CREATE TABLE IF NOT EXISTS upcoming_matches
                          (id INTEGER PRIMARY KEY, home_team TEXT, away_team TEXT, match_date TEXT, predictions TEXT)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS historical_matches
                          (id INTEGER PRIMARY KEY, home_team TEXT, away_team TEXT, match_date TEXT, home_goals INTEGER, away_goals INTEGER)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS team_statistics
                          (team_name TEXT PRIMARY KEY, matches_played INTEGER, wins INTEGER, draws INTEGER, losses INTEGER, goals_for INTEGER, goals_against INTEGER, points INTEGER)''')
        conn.commit()
        
        # Use real team names from MatlaBz mappings
        real_teams = [
            # Premier League
            'Manchester City', 'Liverpool', 'Chelsea', 'Arsenal', 'Tottenham', 
            'Manchester United', 'West Ham', 'Aston Villa', 'Newcastle', 'Crystal Palace',
            'Brighton', 'Brentford', 'Everton', 'Fulham', 'Wolves', 'Leicester',
            'Leeds United', 'Southampton', 'Burnley', 'Norwich City',
            # La Liga
            'Real Madrid', 'Barcelona', 'Atletico Madrid', 'Sevilla', 'Real Sociedad',
            'Villarreal', 'Athletic Bilbao', 'Valencia', 'Real Betis', 'Getafe',
            'Celta Vigo', 'Espanyol', 'Alaves', 'Osasuna', 'Cadiz', 'Elche',
            'Mallorca', 'Rayo Vallecano', 'Granada', 'Levante',
            # Serie A (added for more variety)
            'AC Milan', 'Inter Milan', 'Napoli', 'Juventus', 'AS Roma', 'Lazio',
            'Atalanta', 'Fiorentina', 'Sassuolo', 'Verona', 'Torino', 'Bologna',
            'Udinese', 'Empoli', 'Sampdoria', 'Genoa', 'Cagliari', 'Spezia',
            'Venezia', 'Salernitana',
            # Bundesliga (added for more variety)
            'Bayern Munich', 'Borussia Dortmund', 'RB Leipzig', 'Bayer Leverkusen',
            'Union Berlin', 'Freiburg', 'Cologne', 'Mainz', 'Hoffenheim', 'Monchengladbach',
            'Frankfurt', 'Wolfsburg', 'Bochum', 'Augsburg', 'Stuttgart', 'Hertha Berlin',
            'Arminia Bielefeld', 'Greuther Furth'
        ]
        teams = random.sample(list(set(real_teams)), min(20, len(set(real_teams))))  # Select 20 unique real teams
        
        # Generate upcoming matches
        upcoming_ids = []
        for i in range(20):
            home = random.choice(teams)
            away = random.choice([t for t in teams if t != home])
            match_date = datetime.now() + timedelta(days=random.randint(1, 30))
            cursor.execute("INSERT INTO upcoming_matches (home_team, away_team, match_date) VALUES (?, ?, ?)",
                           (home, away, match_date.isoformat()))
            upcoming_ids.append(cursor.lastrowid)
        
        # Generate historical matches
        for i in range(50):  # Generate 50 historical matches
            home = random.choice(teams)
            away = random.choice([t for t in teams if t != home])
            match_date = datetime.now() - timedelta(days=random.randint(1, 365))
            home_goals = random.randint(0, 5)
            away_goals = random.randint(0, 5)
            cursor.execute("INSERT INTO historical_matches (home_team, away_team, match_date, home_goals, away_goals) VALUES (?, ?, ?, ?, ?)",
                           (home, away, match_date.isoformat(), home_goals, away_goals))
        
        # Generate synthetic predictions for historical matches
        cursor.execute("DROP TABLE IF EXISTS predictions")
        conn.commit()
        cursor.execute('''CREATE TABLE predictions
                          (id INTEGER PRIMARY KEY, match_id INTEGER, prediction TEXT, timestamp TEXT)''')
        conn.commit()
        
        # Debug: Print schema
        cursor.execute("PRAGMA table_info(predictions)")
        print("Predictions table schema:", cursor.fetchall())
        
        historical_ids = [row[0] for row in cursor.execute("SELECT id FROM historical_matches").fetchall()]
        for match_id in historical_ids:
            pred = {
                'home_win_prob': random.uniform(0, 1),
                'draw_prob': random.uniform(0, 1),
                'away_win_prob': random.uniform(0, 1),
                'predicted_score': f"{random.randint(0,5)}-{random.randint(0,5)}"
            }
            timestamp = (datetime.now() - timedelta(days=random.randint(1, 365))).isoformat()
            cursor.execute("INSERT INTO predictions (match_id, prediction, timestamp) VALUES (?, ?, ?)",
                           (match_id, json.dumps(pred), timestamp))
        
        # Generate team statistics
        for team in teams:
            matches_played = random.randint(10, 50)
            wins = random.randint(0, matches_played)
            draws = random.randint(0, matches_played - wins)
            losses = matches_played - wins - draws
            goals_for = random.randint(0, 100)
            goals_against = random.randint(0, 100)
            points = wins * 3 + draws
            cursor.execute("INSERT OR REPLACE INTO team_statistics VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                           (team, matches_played, wins, draws, losses, goals_for, goals_against, points))
        
        conn.commit()
        conn.close()
        print(f"Generated synthetic data for {len(teams)} teams, including historical matches and predictions, in {self.db_path}")

if __name__ == "__main__":
    generator = SyntheticDataGenerator()
    generator.generate_autonomous_data()
