import sqlite3
import pandas as pd

def check_weight_data():
    db_path = 'db/keiba_v4.3_syndicate.db'
    conn = sqlite3.connect(db_path)
    
    # Check race_results columns for weight info
    print("Checking weight columns...")
    query = """
    SELECT 
        horse_weight,
        weight_diff,
        rank,
        odds
    FROM race_results 
    WHERE weight_diff IS NOT NULL
    LIMIT 10
    """
    df = pd.read_sql_query(query, conn)
    
    with open('check_weight_output.txt', 'w', encoding='utf-8') as f:
        f.write("Weight Data Sample:\n")
        f.write(df.to_string() + "\n")
        f.write("\nDtypes:\n")
        f.write(str(df.dtypes) + "\n")
        
    conn.close()

if __name__ == "__main__":
    check_weight_data()
