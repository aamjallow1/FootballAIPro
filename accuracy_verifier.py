import os
import sqlite3
import pandas as pd
import json
from datetime import datetime
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

class AutonomousAccuracyVerifier:
    def __init__(self, data_dir="data/autonomous"):
        self.data_dir = data_dir
        self.db_path = os.path.join(data_dir, "autonomous_football.db")
    
    def verify_accuracy(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Debug: Print schema
        cursor.execute("PRAGMA table_info(predictions)")
        print("Predictions table schema:", cursor.fetchall())
        
        try:
            # Load historical predictions and actual outcomes
            df = pd.read_sql_query("""
                SELECT p.prediction, h.home_goals, h.away_goals
                FROM predictions p
                JOIN historical_matches h ON p.match_id = h.id
            """, conn)
            
            if df.empty:
                return {"accuracy": 0.0, "precision": 0.0, "recall": 0.0, "f1_score": 0.0}
            
            # Parse predictions and determine predicted and actual outcomes
            predicted = []
            actual = []
            for _, row in df.iterrows():
                pred = json.loads(row['prediction'])
                predicted_outcome = 'home' if pred['home_win_prob'] > max(pred['draw_prob'], pred['away_win_prob']) else 'draw' if pred['draw_prob'] > pred['away_win_prob'] else 'away'
                actual_outcome = 'home' if row['home_goals'] > row['away_goals'] else 'draw' if row['home_goals'] == row['away_goals'] else 'away'
                predicted.append(predicted_outcome)
                actual.append(actual_outcome)
            
            accuracy = accuracy_score(actual, predicted)
            precision = precision_score(actual, predicted, average='weighted', zero_division=0)
            recall = recall_score(actual, predicted, average='weighted', zero_division=0)
            f1 = f1_score(actual, predicted, average='weighted', zero_division=0)
            
            # Store metrics
            cursor.execute('''CREATE TABLE IF NOT EXISTS accuracy_metrics
                              (date TEXT, accuracy REAL, precision REAL, recall REAL, f1_score REAL)''')
            cursor.execute("INSERT INTO accuracy_metrics VALUES (?, ?, ?, ?, ?)",
                           (datetime.now().isoformat(), accuracy, precision, recall, f1))
            conn.commit()
            
            return {
                "accuracy": accuracy,
                "precision": precision,
                "recall": recall,
                "f1_score": f1
            }
        finally:
            conn.close()

if __name__ == "__main__":
    verifier = AutonomousAccuracyVerifier()
    metrics = verifier.verify_accuracy()
    print("Accuracy Metrics:", metrics)
