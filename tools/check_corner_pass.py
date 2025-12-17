import sqlite3
import pandas as pd

def check_corner():
    db_path = 'db/keiba_v4.3_syndicate.db'
    conn = sqlite3.connect(db_path)
    
    query = """
    SELECT corner_pass, count(*) as cnt 
    FROM race_results 
    WHERE corner_pass IS NOT NULL 
    GROUP BY corner_pass 
    ORDER BY cnt DESC 
    LIMIT 20
    """
    
    with open('corner_pass_sample.txt', 'w', encoding='utf-8') as f:
        print("Executing query...") # Keep console output for status
        df = pd.read_sql_query(query, conn)
        f.write("Corner Pass Sample:\\n")
        f.write(df.to_string() + "\\n")
        
        # Also check race course codes
        query_course = "SELECT DISTINCT course_div, track_type FROM races LIMIT 10"
        df_course = pd.read_sql_query(query_course, conn)
        f.write("\\nSample Course/Track:\\n")
        f.write(df_course.to_string() + "\\n")
    
    conn.close()

if __name__ == "__main__":
    check_corner()
