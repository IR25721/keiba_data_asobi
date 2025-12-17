import sqlite3

db_path = 'db/keiba_v4.3_syndicate.db'
print(f'Connecting to {db_path}...')

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    with open('schema_info.txt', 'w', encoding='utf-8') as f:
        # Get list of tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        f.write(f'Tables: {[t[0] for t in tables]}\\n')
        
        # Check columns for key tables
        target_tables = ['breeding_horses', 'race_results', 'races', 'horses', 'jockeys', 'trainers']
        existing_tables = [t[0] for t in tables]
        
        for table in target_tables:
            if table in existing_tables:
                try:
                    cursor.execute(f"PRAGMA table_info({table})")
                    columns = [col[1] for col in cursor.fetchall()]
                    f.write(f'\\nColumns in {table}: {columns}\\n')
                except Exception as e:
                    f.write(f'Could not get info for {table}: {e}\\n')
            else:
                f.write(f'\\nTable {table} NOT FOUND in database.\\n')
            
    conn.close()
except Exception as e:
    print(f'Error: {e}')
