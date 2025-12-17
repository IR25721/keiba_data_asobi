import sqlite3
import pandas as pd

def check():
    db_path = 'db/keiba_v4.3_syndicate.db'
    conn = sqlite3.connect(db_path)
    
    query = """
    SELECT h.horse_id, h.name, h.lineage_name 
    FROM horses h
    JOIN race_results rr ON h.horse_id = rr.horse_id
    WHERE h.lineage_name IS NOT NULL AND h.lineage_name != ''
    LIMIT 20
    """
    
    print("Executing query...")
    df = pd.read_sql_query(query, conn)
    print(df)
    
    # Check count of missing lineage
    count_query = """
    SELECT count(*) 
    FROM horses h
    JOIN race_results rr ON h.horse_id = rr.horse_id
    WHERE h.lineage_name IS NULL OR h.lineage_name = ''
    """
    missing_count = pd.read_sql_query(count_query, conn).iloc[0,0]
    print(f"\nMissing lineage count: {missing_count}")
    
    conn.close()

if __name__ == "__main__":
    check()
