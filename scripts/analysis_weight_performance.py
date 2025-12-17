import sqlite3
import pandas as pd
import numpy as np

def analyze_weight_performance(db_path='db/keiba_v4.3_syndicate.db', output_csv='weight_performance.csv'):
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    
    query = """
    SELECT 
        weight_diff,
        rank,
        odds
    FROM race_results 
    WHERE weight_diff IS NOT NULL 
      AND rank IS NOT NULL 
      AND odds IS NOT NULL
    """
    
    print("Executing query...")
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    print(f"Data loaded. Found {len(df)} records.")
    
    # Define buckets
    # -20 ~ -10 (Fatigue/Sickness)
    # -9 ~ -4   (Significant Loss)
    # -3 ~ +3   (Stable)
    # +4 ~ +9   (Significant Gain/Growth)
    # +10 ~ +20 (Overweight/Growth)
    
    bins = [-100, -10, -4, 4, 10, 100]
    labels = ['Large Loss (<-10)', 'Moderate Loss (-9 to -4)', 'Stable (-3 to +3)', 'Moderate Gain (+4 to +9)', 'Large Gain (>+10)']
    
    # Adjust bins slightly to correct edge cases?
    # Actually, pandas cut uses ( ] by default (right inclusive).
    # so (-100, -10] covers -20, -10.
    # (-10, -4] covers -9, -4.
    # (-4, 4] covers -3, 4. Wait, we want -3 to +3.
    # If integer, cut behavior:
    # (-100, -10] -> includes -10.
    # (-10, -4] -> includes -4.
    # (-4, 3] -> includes 3.
    # (3, 9] -> includes 9.
    # (9, 100] -> includes 10.
    
    # Let's define bins precisely for integers
    # We want:
    # ... <= -10
    # -9 <= x <= -4
    # -3 <= x <= 3
    # 4 <= x <= 9
    # 10 <= ...
    
    # Bins: -inf, -9.5, -3.5, 3.5, 9.5, inf
    bins = [-np.inf, -9.5, -3.5, 3.5, 9.5, np.inf]
    labels = ['Large Loss (<-10)', 'Moderate Loss (-4 to -9)', 'Stable (-3 to +3)', 'Moderate Gain (+4 to +9)', 'Large Gain (>+10)']
    
    print("Bucketing weight changes...")
    df['weight_category'] = pd.cut(df['weight_diff'], bins=bins, labels=labels)
    
    # Aggregate
    print("Aggregating stats...")
    grouped = df.groupby('weight_category', observed=False).agg(
        race_count=('rank', 'count'),
        win_count=('rank', lambda x: (x==1).sum()),
        total_return=('odds', lambda x: x[df.loc[x.index, 'rank']==1].sum())
    ).reset_index()
    
    # Calculate metrics
    grouped['win_rate_pct'] = (grouped['win_count'] / grouped['race_count']) * 100
    grouped['roi_pct'] = (grouped['total_return'] * 100) / (grouped['race_count'] * 100) * 100
    
    print("\n=== Weight Change vs Performance ===")
    print(grouped.to_string(index=False, float_format="%.2f"))
    
    grouped.to_csv(output_csv, index=False)
    print(f"\nReport saved to {output_csv}")
    
    # Check for "Sweet Spot" (e.g. detailed histogram)
    print("\nDetailed Single Value Analysis (Center Range):")
    df_detail = df[(df['weight_diff'] >= -10) & (df['weight_diff'] <= 10)]
    grouped_detail = df_detail.groupby('weight_diff').agg(
        race_count=('rank', 'count'),
        win_rate_pct=('rank', lambda x: (x==1).mean() * 100),
        roi_pct=('odds', lambda x: (x[df_detail.loc[x.index, 'rank']==1].sum() * 100) / (x.count() * 100) * 100)
    ).reset_index()
    print(grouped_detail.to_string(index=False, float_format="%.2f"))

if __name__ == "__main__":
    analyze_weight_performance()
