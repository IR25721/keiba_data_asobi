import sqlite3
import pandas as pd

def check_races_schema():
    db_path = 'db/keiba_v4.3_syndicate.db'
    conn = sqlite3.connect(db_path)
    
    print("Checking races schema...")
    df = pd.read_sql_query("PRAGMA table_info(races)", conn)
    
    with open('check_races_schema_output.txt', 'w', encoding='utf-8') as f:
        f.write(df.to_string() + "\\n")
        
    conn.close()

if __name__ == "__main__":
    check_races_schema()
