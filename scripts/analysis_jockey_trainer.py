import sqlite3
import pandas as pd
import numpy as np

def analyze_jockey_trainer(db_path='db/keiba_v4.3_syndicate.db', output_csv='jockey_trainer_report.csv'):
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    
    query = """
    SELECT 
        j.name as jockey,
        t.name as trainer,
        COUNT(*) as race_count,
        SUM(CASE WHEN rr.rank = 1 THEN 1 ELSE 0 END) as win_count,
        SUM(CASE WHEN rr.rank = 1 THEN rr.odds ELSE 0 END) as total_return
    FROM race_results rr
    JOIN jockeys j ON rr.jockey_id = j.jockey_id
    JOIN trainers t ON rr.trainer_id = t.trainer_id
    WHERE rr.rank IS NOT NULL 
      AND rr.odds IS NOT NULL
    GROUP BY j.name, t.name
    HAVING race_count >= 20
    """
    
    print("Executing query... (this might take a moment)")
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    print(f"Data loaded. Found {len(df)} pairs with >= 20 races.")
    
    # Calculate metrics
    df['win_rate_pct'] = (df['win_count'] / df['race_count']) * 100
    df['roi_pct'] = (df['total_return'] * 100) / (df['race_count'] * 100) * 100
    
    # 1. Golden Combos (High Win Rate)
    # Filter for significant win rate
    print("\n=== Top 20 Golden Combos (Best Win Rate) ===")
    df_win = df.sort_values(by='win_rate_pct', ascending=False).head(20)
    print(df_win[['jockey', 'trainer', 'race_count', 'win_rate_pct', 'roi_pct']].to_string(index=False, float_format="%.2f"))
    
    # 2. Value Combos (High ROI)
    print("\n=== Top 20 Value Combos (Best ROI) ===")
    df_roi = df.sort_values(by='roi_pct', ascending=False).head(20)
    print(df_roi[['jockey', 'trainer', 'race_count', 'win_rate_pct', 'roi_pct']].to_string(index=False, float_format="%.2f"))
    
    # 3. Dangerous Pairs (High Volume, Low Win Rate)
    # Filter: Count > 50, Win Rate < 5%
    df_bad = df[(df['race_count'] > 50) & (df['win_rate_pct'] < 5.0)].sort_values(by='race_count', ascending=False).head(20)
    print("\n=== Dangerous Pairs (Frequent but Low Win Rate) ===")
    print(df_bad[['jockey', 'trainer', 'race_count', 'win_rate_pct', 'roi_pct']].to_string(index=False, float_format="%.2f"))

    # Save to CSV
    df.to_csv(output_csv, index=False)
    print(f"\nFull report saved to {output_csv}")

if __name__ == "__main__":
    analyze_jockey_trainer()
