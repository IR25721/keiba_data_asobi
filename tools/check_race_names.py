import sqlite3
import pandas as pd

def check_race_names():
    db_path = 'db/keiba_v4.3_syndicate.db'
    conn = sqlite3.connect(db_path)
    
    print("Checking race name samples...")
    query = """
    SELECT name FROM races LIMIT 50
    """
    df = pd.read_sql_query(query, conn)
    
    with open('logs/race_name_samples.txt', 'w', encoding='utf-8') as f:
        f.write(df.to_string())
        
    conn.close()

if __name__ == "__main__":
    check_race_names()
