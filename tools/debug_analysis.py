import sqlite3
import pandas as pd

def debug_db():
    db_path = 'db/keiba_v4.3_syndicate.db'
    print(f"Connecting to {db_path}...")
    conn = sqlite3.connect(db_path)
    
    with open('debug_output.txt', 'w', encoding='utf-8') as f:
        tables = ['race_results', 'horses', 'breeding_horses']
        
        for table in tables:
            f.write(f"\\n--- Checking table: {table} ---\\n")
            try:
                count = pd.read_sql_query(f'SELECT COUNT(*) FROM {table}', conn).iloc[0,0]
                f.write(f'Row count: {count}\\n')
                
                if count > 0:
                    f.write('Sample data (first 3 rows):\\n')
                    df = pd.read_sql_query(f'SELECT * FROM {table} LIMIT 3', conn)
                    f.write(df.head().to_string() + '\\n')
                    
                    if 'horse_id' in df.columns:
                        f.write(f"horse_id Dtype: {df['horse_id'].dtype}\\n")
                        f.write(f"Sample horse_ids: {df['horse_id'].tolist()}\\n")
            except Exception as e:
                f.write(f"Error reading {table}: {e}\\n")

        # Check joinability
        f.write("\n--- Checking Joinability ---\\n")
        try:
            join_query = """
            SELECT count(*) 
            FROM race_results rr
            JOIN horses h ON rr.horse_id = h.horse_id
            LIMIT 10
            """
            join_count = pd.read_sql_query(join_query, conn).iloc[0,0]
            f.write(f"Join race_results <-> horses count matching: {join_count}\\n")
            
            join_query2 = """
            SELECT count(*) 
            FROM horses h
            JOIN breeding_horses bh ON h.horse_id = bh.horse_id
            LIMIT 10
            """
            join_count2 = pd.read_sql_query(join_query2, conn).iloc[0,0]
            f.write(f"Join horses <-> breeding_horses count matching: {join_count2}\\n")

        except Exception as e:
            f.write(f"Error checking joins: {e}\\n")

    conn.close()

if __name__ == "__main__":
    debug_db()
