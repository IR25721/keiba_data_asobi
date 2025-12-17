import sqlite3
import pandas as pd
import numpy as np

def analyze_bloodline_roi(db_path='db/keiba_v4.3_syndicate.db', output_csv='bloodline_roi_report.csv'):
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    
    query = """
    SELECT 
        h.lineage_name,
        COUNT(*) as race_count,
        SUM(CASE WHEN rr.rank = 1 THEN 1 ELSE 0 END) as win_count,
        SUM(CASE WHEN rr.rank = 1 THEN rr.odds ELSE 0 END) as total_return,
        COUNT(*) * 100 as total_bet_amount
    FROM race_results rr
    JOIN horses h ON rr.horse_id = h.horse_id
    WHERE rr.rank IS NOT NULL 
      AND rr.odds IS NOT NULL
      AND h.lineage_name IS NOT NULL
      AND h.lineage_name != ''
    GROUP BY h.lineage_name
    """
    
    print("Executing query... (this might take a moment)")
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    print(f"Data loaded. Found {len(df)} lineages.")
    
    # Calculate metrics
    # Note: total_bet_amount is calculated as 100 yen per race
    # ROI = (Total Return * 100 yen) / Total Bet Amount
    # But wait, 'odds' is the multiplier. Return = odds * 100.
    # So total_return in query is Sum of Odds.
    # actual_money_return = Sum(odds * 100) = Sum(odds) * 100
    # ROI = (Sum(odds) * 100) / (Count * 100) = Sum(odds) / Count * 100 ? No.
    # ROI % = (Return / Investment) * 100
    # ROI % = ( (Sum(odds) * 100) / (Count * 100) ) * 100 = (Sum(odds) / Count) * 100
    
    # Let's handle it carefully using vectorized operations
    df['total_money_return'] = df['total_return'] * 100
    df['bet_amount'] = df['race_count'] * 100
    df['roi_pct'] = (df['total_money_return'] / df['bet_amount']) * 100
    df['win_rate_pct'] = (df['win_count'] / df['race_count']) * 100
    
    # Filter for significance
    min_races = 50
    print(f"Filtering for lineages with at least {min_races} races...")
    df_filtered = df[df['race_count'] >= min_races].copy()
    
    # Sort by ROI descending
    df_sorted = df_filtered.sort_values(by='roi_pct', ascending=False)
    
    # Display top 20
    print("\n=== Top 20 Bloodlines by ROI (Min 50 races) ===")
    print(df_sorted[['lineage_name', 'race_count', 'win_rate_pct', 'roi_pct']].head(20).to_string(index=False, float_format="%.2f"))
    
    # Display "Popular but unprofitable" (High count, Low ROI)
    # Filter for top 20% by race count
    high_count_threshold = df_filtered['race_count'].quantile(0.8)
    df_popular = df_filtered[df_filtered['race_count'] >= high_count_threshold].sort_values(by='roi_pct')
    
    print("\n=== Popular Bloodlines (Most raced) sorted by ROI ===")
    print(df_popular[['lineage_name', 'race_count', 'win_rate_pct', 'roi_pct']].head(10).to_string(index=False, float_format="%.2f"))

    # Save to CSV
    df_sorted.to_csv(output_csv, index=False)
    print(f"\nFull report saved to {output_csv}")

if __name__ == "__main__":
    analyze_bloodline_roi()
