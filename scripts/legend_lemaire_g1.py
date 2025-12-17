import sqlite3
import pandas as pd
import numpy as np
import os

def analyze_lemaire_g1(db_path='db/keiba_v4.3_syndicate.db', output_csv='reports/legend_lemaire_g1.csv'):
    if not os.path.exists(db_path) and os.path.exists('../' + db_path):
         db_path = '../' + db_path
         
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    
    # Logic:
    # 1. Get Race Results, joined with Races (for Grade) and Jockeys (for Name).
    # 2. Filter Grade 'A' for G1.
    
    query = """
    SELECT 
        r.grade,
        j.name AS jockey_name,
        rr.rank,
        rr.odds,
        rr.popularity
    FROM race_results rr
    JOIN races r ON rr.race_id = r.race_id
    JOIN jockeys j ON rr.jockey_id = j.jockey_id
    WHERE rr.rank IS NOT NULL
      AND r.grade IS NOT NULL
      AND j.name IS NOT NULL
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
    
    # Define G1 vs Others
    # 'A' = G1, 'B'=G2, 'C'=G3. 
    # Let's verify exact codes. User said A is G1.
    df['is_g1'] = df['grade'] == 'A'
    
    # Filter for Lemaire (C.ルメール or ルメール)
    # Check exact name in DB. usually 'ルメール'.
    # Let's find top jockeys first to see names.
    top_jockeys = df['jockey_name'].value_counts().head(20).index.tolist()
    print(f"Top Jockeys sample: {top_jockeys[:5]}")
    
    lemaire_name = next((name for name in top_jockeys if 'ルメール' in name), None)
    if not lemaire_name:
        print("Warning: Lemaire not found in top jockeys. Searching all...")
        lemaire_name = df[df['jockey_name'].str.contains('ルメール')]['jockey_name'].unique()[0]
    
    print(f"Analyzing for: {lemaire_name}")
    
    # --- Part 1: Lemaire G1 vs Non-G1 ---
    df_lemaire = df[df['jockey_name'] == lemaire_name].copy()
    
    grouped_l = df_lemaire.groupby('is_g1').agg(
        race_count=('rank', 'count'),
        win_count=('rank', lambda x: (x==1).sum()),
        total_return=('odds', lambda x: x[df_lemaire.loc[x.index, 'rank']==1].sum())
    )
    grouped_l['win_rate'] = (grouped_l['win_count'] / grouped_l['race_count'] * 100).round(2)
    grouped_l['roi'] = (grouped_l['total_return'] / grouped_l['race_count'] * 100).round(1)
    
    print(f"\n=== {lemaire_name} Performance: G1 vs Regular ===")
    print(grouped_l[['race_count', 'win_rate', 'roi']])


    # --- Part 2: Top Jockeys in G1 ---
    print("\n=== Top Jockeys in G1 Races ===")
    df_g1 = df[df['is_g1']].copy()
    
    # Filter jockeys with at least 10 G1 rides to avoid noise (or 5 if data is small)
    g1_counts = df_g1['jockey_name'].value_counts()
    active_g1_jockeys = g1_counts[g1_counts >= 10].index
    
    df_g1_active = df_g1[df_g1['jockey_name'].isin(active_g1_jockeys)]
    
    grouped_g1 = df_g1_active.groupby('jockey_name').agg(
        race_count=('rank', 'count'),
        win_count=('rank', lambda x: (x==1).sum()),
        total_return=('odds', lambda x: x[df_g1_active.loc[x.index, 'rank']==1].sum())
    )
    grouped_g1['win_rate'] = (grouped_g1['win_count'] / grouped_g1['race_count'] * 100).round(2)
    grouped_g1['roi'] = (grouped_g1['total_return'] / grouped_g1['race_count'] * 100).round(1)
    
    # Sort by Win Rate
    sorted_g1 = grouped_g1.sort_values('win_rate', ascending=False).head(10)
    print(sorted_g1[['race_count', 'win_rate', 'roi']])
    
    # Also sort by ROI
    print("\n=== Best ROI Jockeys in G1 (Value) ===")
    sorted_roi = grouped_g1.sort_values('roi', ascending=False).head(5)
    print(sorted_roi[['race_count', 'win_rate', 'roi']])
    
    # Save results
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    sorted_g1.to_csv(output_csv)
    print(f"\nReport saved to {output_csv}")

if __name__ == "__main__":
    analyze_lemaire_g1()
