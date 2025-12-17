import sqlite3
import pandas as pd

def check_jockey_trainer():
    db_path = 'db/keiba_v4.3_syndicate.db'
    conn = sqlite3.connect(db_path)
    
    with open('check_jt_output.txt', 'w', encoding='utf-8') as f:
        # Check race_results columns
        f.write("Checking race_results sample...\\n")
        df_rr = pd.read_sql_query("SELECT jockey_id, trainer_id, rank, odds FROM race_results LIMIT 5", conn)
        f.write(df_rr.to_string() + "\\n")
        
        # Check jockeys name
        f.write("\\nChecking jockeys sample...\\n")
        df_j = pd.read_sql_query("SELECT jockey_id, name, name_kana FROM jockeys LIMIT 5", conn)
        f.write(df_j.to_string() + "\\n")
        
        # Check trainers name
        f.write("\\nChecking trainers sample...\\n")
        df_t = pd.read_sql_query("SELECT trainer_id, name, name_kana FROM trainers LIMIT 5", conn)
        f.write(df_t.to_string() + "\\n")
        
        # Check join
        f.write("\\nChecking Joinability...\\n")
        query = """
        SELECT 
            j.name as jockey,
            t.name as trainer,
            count(*) as cnt
        FROM race_results rr
        LEFT JOIN jockeys j ON rr.jockey_id = j.jockey_id
        LEFT JOIN trainers t ON rr.trainer_id = t.trainer_id
        GROUP BY j.name, t.name
        ORDER BY cnt DESC
        LIMIT 5
        """
        df_join = pd.read_sql_query(query, conn)
        f.write(df_join.to_string() + "\\n")

    conn.close()

if __name__ == "__main__":
    check_jockey_trainer()
