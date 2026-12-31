
import sqlite3
from pathlib import Path

# Locate database inside backend folder
BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "devpilot.db"

print("Database location:", DB_PATH)
print("Database exists:", DB_PATH.exists())

connection = sqlite3.connect(DB_PATH)

cursor = connection.cursor()

cursor.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
)

tables = cursor.fetchall()

print("\nDatabase tables:")

for table in tables:
    print(table[0])

connection.close()

