import sqlite3
import pandas as pd

def check_name_data():
    db_path = 'db/keiba_v4.3_syndicate.db'
    conn = sqlite3.connect(db_path)
    
    # Check name_kana and sample names
    print("Checking name samples...")
    query = """
    SELECT 
        horse_id,
        name,
        name_kana
    FROM horses 
    ORDER BY total_prize DESC
    LIMIT 20
    """
    df = pd.read_sql_query(query, conn)
    
    with open('check_name_output.txt', 'w', encoding='utf-8') as f:
        f.write("Name Data Sample (Top Prize Horses):\n")
        f.write(df.to_string() + "\n")
        
    conn.close()

if __name__ == "__main__":
    check_name_data()
