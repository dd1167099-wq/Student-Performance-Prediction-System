import sqlite3

# Database Connect
conn = sqlite3.connect("student.db")

cursor = conn.cursor()

# Table Create
cursor.execute("""
CREATE TABLE IF NOT EXISTS predictions (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    hours REAL,

    attendance REAL,

    previous_score REAL,

    prediction REAL

)
""")

conn.commit()

conn.close()

print("Database Created Successfully!")