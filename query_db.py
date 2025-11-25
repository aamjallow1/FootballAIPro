import sqlite3

conn = sqlite3.connect('data/autonomous/autonomous_football.db')
cursor = conn.cursor()

# Count upcoming_matches
cursor.execute("SELECT count(*) FROM upcoming_matches")
print("Upcoming matches count:", cursor.fetchone()[0])

# Sample data from upcoming_matches
cursor.execute("SELECT * FROM upcoming_matches LIMIT 5")
print("Sample upcoming matches:")
for row in cursor.fetchall():
    print(row)

# Count predictions
cursor.execute("SELECT count(*) FROM predictions")
print("Predictions count:", cursor.fetchone()[0])

# Sample predictions
cursor.execute("SELECT * FROM predictions LIMIT 5")
print("Sample predictions:")
for row in cursor.fetchall():
    print(row)

conn.close()