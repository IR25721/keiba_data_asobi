import sqlite3
import pandas as pd
import numpy as np

def analyze_summer_fillies(db_path='db/keiba_v4.3_syndicate.db', output_csv='legend_summer_fillies.csv'):
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    
    # 1=Male, 2=Female, 3=Gelding
    # We need race date (YYYY-MM-DD) to extract month
    query = """
    SELECT 
        r.date,
        h.sex_code,
        rr.rank,
        rr.odds
    FROM race_results rr
    JOIN races r ON rr.race_id = r.race_id
    JOIN horses h ON rr.horse_id = h.horse_id
    WHERE r.date IS NOT NULL 
      AND h.sex_code IS NOT NULL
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
    # Ensure sex_code is int (sometimes it might be strings '1', '2')
    df['sex_code'] = pd.to_numeric(df['sex_code'], errors='coerce')
    
    # Map sex code
    sex_map = {1: 'Male', 2: 'Female', 3: 'Gelding'}
    df['sex'] = df['sex_code'].map(sex_map)
    
    # Extract Month
    # Date format is usually 'YYYY-MM-DD' or 'YYYY/MM/DD'
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.month
    
    # Group by Month and Sex
    print("Aggregating stats...")
    grouped = df.groupby(['month', 'sex']).agg(
        race_count=('rank', 'count'),
        win_count=('rank', lambda x: (x==1).sum()),
        total_return=('odds', lambda x: x[df.loc[x.index, 'rank']==1].sum())
    ).reset_index()
    
    # Calculate Metrics
    grouped['win_rate_pct'] = (grouped['win_count'] / grouped['race_count']) * 100
    grouped['roi_pct'] = (grouped['total_return'] * 100) / (grouped['race_count'] * 100) * 100
    grouped['roi_pct'] = grouped['roi_pct'].round(1)
    grouped['win_rate_pct'] = grouped['win_rate_pct'].round(2)
    
    # Pivot for better view (Rows=Month, Cols=Sex stats)
    # We want to compare ROI specifically
    pivot_roi = grouped.pivot(index='month', columns='sex', values='roi_pct')
    pivot_win = grouped.pivot(index='month', columns='sex', values='win_rate_pct')
    
    print("\n=== Monthly ROI by Gender ===")
    print(pivot_roi.to_string())
    
    print("\n=== Monthly Win Rate by Gender ===")
    print(pivot_win.to_string())
    
    # Check Summer (Jun-Sep) vs Winter (Dec-Feb)
    print("\n--- Season Summary (ROI) ---")
    summer_mask = df['month'].isin([6, 7, 8, 9])
    winter_mask = df['month'].isin([12, 1, 2])
    
    def get_roi(mask, label):
        sub = df[mask]
        g = sub.groupby('sex').agg(
            wins=('rank', lambda x: (x==1).sum()),
            count=('rank', 'count'),
            ret=('odds', lambda x: x[df.loc[x.index, 'rank']==1].sum())
        )
        g['roi'] = (g['ret'] / g['count']) * 100
        print(f"\n[{label}]")
        print(g[['roi', 'count']].round(1))

    get_roi(summer_mask, "SUMMER (6-9)")
    get_roi(winter_mask, "WINTER (12-2)")

    grouped.to_csv(output_csv, index=False)
    print(f"\nReport saved to {output_csv}")

if __name__ == "__main__":
    analyze_summer_fillies()
