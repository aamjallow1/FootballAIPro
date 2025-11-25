import sqlite3

def init_db(db_path='football_data.db'):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    # Create upcoming_matches table
    c.execute('''
        CREATE TABLE IF NOT EXISTS upcoming_matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            home_team TEXT,
            away_team TEXT,
            competition TEXT
        )
    ''')
    
    # Create predictions table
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

if __name__ == "__main__":
    init_db()
