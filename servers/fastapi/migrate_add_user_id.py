#!/usr/bin/env python3
"""Migration script to add user_id column to presentations table."""
import sqlite3
import os
import sys

# Find the database file
db_paths = [
    "/app/app_data/fastapi.db",
    "/app/servers/fastapi/container.db",
    "/app/container.db",
]

db_path = None
for path in db_paths:
    if os.path.exists(path):
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='presentations'")
        if cursor.fetchone():
            db_path = path
            conn.close()
            break
        conn.close()

if not db_path:
    print("ERROR: Could not find database with presentations table")
    sys.exit(1)

print(f"Found database at: {db_path}")

# Connect and check if column exists
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get current columns
cursor.execute("PRAGMA table_info(presentations)")
columns = [row[1] for row in cursor.fetchall()]
print(f"Current columns: {columns}")

if "user_id" in columns:
    print("Column user_id already exists. No migration needed.")
    conn.close()
    sys.exit(0)

# Add the column
print("Adding user_id column...")
try:
    cursor.execute("ALTER TABLE presentations ADD COLUMN user_id TEXT")
    conn.commit()
    print("SUCCESS: user_id column added successfully")
    
    # Create index
    try:
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_presentations_user_id ON presentations(user_id)")
        conn.commit()
        print("SUCCESS: Index created successfully")
    except Exception as e:
        print(f"WARNING: Could not create index: {e}")
    
except Exception as e:
    print(f"ERROR: Failed to add column: {e}")
    conn.rollback()
    sys.exit(1)
finally:
    conn.close()

