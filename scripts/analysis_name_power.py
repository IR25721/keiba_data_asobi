import sqlite3
import pandas as pd
import numpy as np

def analyze_name_power(db_path='db/keiba_v4.3_syndicate.db', output_csv='name_power_report.csv'):
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    
    # Get race results with rank, and join with races for prize info, and horses for name
    # Note: prize columns are in `races`
    # We need to compute earnings per race result
    
    print("Executing query...")
    query = """
    SELECT 
        rr.horse_id,
        h.name,
        h.name_kana,
        rr.rank,
        r.prize1,
        r.prize2,
        r.prize3,
        r.prize4,
        r.prize5
    FROM race_results rr
    JOIN horses h ON rr.horse_id = h.horse_id
    JOIN races r ON rr.race_id = r.race_id
    WHERE rr.rank IS NOT NULL
      AND h.name_kana IS NOT NULL
    """
    
    # Chunking might be needed if memory issue, but let's try direct load first
    try:
        df = pd.read_sql_query(query, conn)
    except Exception as e:
        print(f"Error loading full dataset: {e}")
        return

    conn.close()
    print(f"Data loaded. Found {len(df)} race results.")
    
    # Calculate Earnings
    def calc_earnings(row):
        rank = row['rank']
        if rank == 1: return row['prize1']
        elif rank == 2: return row['prize2']
        elif rank == 3: return row['prize3']
        elif rank == 4: return row['prize4']
        elif rank == 5: return row['prize5']
        return 0
    
    # Vectorized calculation might be faster but simple apply is readable
    # Let's optimize a bit using numpy select
    conditions = [
        df['rank'] == 1,
        df['rank'] == 2,
        df['rank'] == 3,
        df['rank'] == 4,
        df['rank'] == 5
    ]
    choices = [
        df['prize1'],
        df['prize2'],
        df['prize3'],
        df['prize4'],
        df['prize5']
    ]
    
    print("Calculating earnings...")
    # fillna(0) for safe processing
    for col in ['prize1', 'prize2', 'prize3', 'prize4', 'prize5']:
        df[col] = df[col].fillna(0)
        
    df['earnings'] = np.select(conditions, choices, default=0)
    
    # Classify Names
    # Sparkly/Modern: Contains 'ー' (long vowel) OR small kana (ッ, ャ, ュ, ョ, ァ, ィ, ゥ, ェ, ォ)
    # Traditional: None of the above
    
    small_kana = ['ッ', 'ャ', 'ュ', 'ョ', 'ァ', 'ィ', 'ゥ', 'ェ', 'ォ', 'ー']
    
    def classify_name(name_kana):
        if not isinstance(name_kana, str): return 'Unknown'
        for char in small_kana:
            if char in name_kana:
                return 'Sparkly/Modern'
        return 'Traditional/Classic'
        
    print("Classifying names...")
    df['name_type'] = df['name_kana'].apply(classify_name)
    
    # Additional Check: Length
    df['name_len'] = df['name_kana'].str.len()
    
    # Group by name_type
    print("Aggregating stats...")
    grouped = df.groupby('name_type').agg(
        total_earnings=('earnings', 'sum'),
        total_races=('rank', 'count'),
        avg_earnings=('earnings', 'mean'),
        avg_rank=('rank', 'mean')
    ).reset_index()
    
    grouped['avg_earnings'] = grouped['avg_earnings'].round(1)
    
    print("\n=== Name Power Analysis ===")
    print(grouped.to_string(index=False))
    
    # Detailed analysis by length
    print("\nBy Name Length:")
    len_group = df.groupby('name_len').agg(
        avg_earnings=('earnings', 'mean'),
        count=('rank', 'count')
    ).reset_index().sort_values('name_len')
    print(len_group.to_string(index=False))

    grouped.to_csv(output_csv, index=False)
    print(f"\nReport saved to {output_csv}")

if __name__ == "__main__":
    analyze_name_power()
