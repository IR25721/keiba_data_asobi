import sqlite3
import pandas as pd
import numpy as np
import os

def analyze_early_born(db_path='db/keiba_v4.3_syndicate.db', output_csv='reports/legend_early_born.csv'):
    # Adjust db_path if running from root
    if not os.path.exists(db_path) and os.path.exists('../' + db_path):
         db_path = '../' + db_path
         
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    
    # Logic:
    # 1. Get Race Date and Birthday to calculate Age.
    # 2. Filter for 2yo and 3yo races using Age calculation.
    #    (2yo: 2.0 <= Age < 3.0, 3yo: 3.0 <= Age < 4.0 approx)
    #    Or just (RaceYear - BirthYear) = Age
    
    query = """
    SELECT 
        r.date,
        h.birthday,
        rr.rank,
        rr.odds
    FROM race_results rr
    JOIN races r ON rr.race_id = r.race_id
    JOIN horses h ON rr.horse_id = h.horse_id
    WHERE h.birthday IS NOT NULL
      AND r.date IS NOT NULL
      AND rr.rank IS NOT NULL
    """
    
    print("Executing query...")
    try:
        df = pd.read_sql_query(query, conn)
    except Exception as e:
        print(f"Error: {e}")
        return
    conn.close()
    
    print(f"Data loaded. Found {len(df)} records.")
    
    # Preprocessing
    df['rank'] = pd.to_numeric(df['rank'], errors='coerce')
    df['odds'] = pd.to_numeric(df['odds'], errors='coerce')
    df = df.dropna(subset=['rank'])
    
    # Calculate Dates
    df['date'] = pd.to_datetime(df['date'])
    df['birthday'] = pd.to_datetime(df['birthday'], errors='coerce')
    df = df.dropna(subset=['birthday'])
    
    # Calculate Age (Year diff is standard in racing)
    # 2yo = RaceYear - BirthYear == 2
    df['race_year'] = df['date'].dt.year
    df['birth_year'] = df['birthday'].dt.year
    df['age'] = df['race_year'] - df['birth_year']
    
    # Filter 2yo and 3yo
    df = df[df['age'].isin([2, 3])]
    print(f"Filtered for 2yo/3yo. Records: {len(df)}")
    
    df['age_category'] = df['age'].astype(str) + 'yo'
    df['birth_month'] = df['birthday'].dt.month.astype(int)

    # Group by Age Category and Birth Month
    print("Aggregating stats...")
    grouped = df.groupby(['age_category', 'birth_month']).agg(
        race_count=('rank', 'count'),
        win_count=('rank', lambda x: (x==1).sum()),
        total_return=('odds', lambda x: x[df.loc[x.index, 'rank']==1].sum())
    ).reset_index()
    
    # Metrics
    grouped['win_rate_pct'] = (grouped['win_count'] / grouped['race_count']) * 100
    grouped['roi_pct'] = (grouped['total_return'] * 100) / (grouped['race_count'] * 100) * 100
    
    # Rounding
    grouped['win_rate_pct'] = grouped['win_rate_pct'].round(2)
    grouped['roi_pct'] = grouped['roi_pct'].round(1)
    
    # Pivot for display
    pivot_view = grouped.pivot(index='birth_month', columns='age_category', values='win_rate_pct')
    
    print("\n=== Win Rate by Birth Month (2yo vs 3yo) ===")
    print(pivot_view.to_string())
    
    pivot_roi = grouped.pivot(index='birth_month', columns='age_category', values='roi_pct')
    print("\n=== ROI by Birth Month (2yo vs 3yo) ===")
    print(pivot_roi.to_string())
    
    # Save
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    grouped.to_csv(output_csv, index=False)
    print(f"\nReport saved to {output_csv}")

if __name__ == "__main__":
    analyze_early_born()
