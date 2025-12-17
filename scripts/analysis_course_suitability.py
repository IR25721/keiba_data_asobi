import sqlite3
import pandas as pd
import numpy as np

def analyze_course_suitability(db_path='db/keiba_v4.3_syndicate.db', output_csv='course_suitability_report_realistic.csv'):
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    
    # Query: Get race info and corner pass, PLUS date and horse_id for sorting
    query = """
    SELECT 
        r.date,
        rr.horse_id,
        r.course_div,
        r.track_type,
        r.distance,
        rr.corner_pass,
        rr.rank,
        rr.odds
    FROM race_results rr
    JOIN races r ON rr.race_id = r.race_id
    WHERE rr.corner_pass IS NOT NULL 
      AND rr.corner_pass != ''
      AND rr.rank IS NOT NULL
      AND rr.odds IS NOT NULL
      AND r.date IS NOT NULL
    """
    
    print("Executing query... (this might take a moment)")
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    print(f"Data loaded. Found {len(df)} records.")
    
    # Sort for time-series analysis
    print("Sorting by date...")
    df['date'] = pd.to_datetime(df['date'])
    df.sort_values(by=['horse_id', 'date'], inplace=True)
    
    # helper: parse last corner position
    def get_final_position(pass_str):
        try:
            parts = pass_str.replace('-', ',').split(',')
            for part in reversed(parts):
                part = part.strip()
                if part.isdigit():
                    return int(part)
            return np.nan
        except:
            return np.nan
            
    print("Parsing corner passes...")
    df['final_corner_pos'] = df['corner_pass'].apply(get_final_position)
    
    # Drop valid positions only for creating the feature, 
    # but we might want to keep the row if we are predicting valid races?
    # Actually, if current race has no corner pass, we can still bet on it if we have history.
    # BUT, our query filters `corner_pass IS NOT NULL`. 
    # So we are analyzing races where we HAVE corner pass data (for the current race),
    # but we will IGNORE it for prediction and look at the PREVIOUS one.
    
    # Categorize Current
    def categorize_position(pos):
        if pd.isna(pos): return np.nan
        if pos == 1:
            return '1.Nige'
        elif 2 <= pos <= 4:
            return '2.Senkou'
        elif 5 <= pos <= 9:
            return '3.Sashi'
        elif pos >= 10:
            return '4.Oikomi'
        return 'Unknown'
        
    df['leg_type_current'] = df['final_corner_pos'].apply(categorize_position)
    
    # SHIFT to get Previous Leg Type
    print("Calculating previous leg type (Lag 1)...")
    df['leg_type_prev'] = df.groupby('horse_id')['leg_type_current'].shift(1)
    
    # Drop rows where we don't have history
    df_clean = df.dropna(subset=['leg_type_prev']).copy()
    print(f"Records with history: {len(df_clean)}")
    
    # Group by CURRENT Course, Track, Distance, but PREVIOUS LegType
    print("Aggregating stats...")
    
    grouped = df_clean.groupby(['course_div', 'track_type', 'distance', 'leg_type_prev']).agg(
        race_count=('rank', 'count'),
        win_count=('rank', lambda x: (x==1).sum()),
        total_return=('odds', lambda x: x[df_clean.loc[x.index, 'rank']==1].sum())
    ).reset_index()
    
    # Calculate metrics
    grouped['win_rate_pct'] = (grouped['win_count'] / grouped['race_count']) * 100
    grouped['roi_pct'] = (grouped['total_return'] * 100) / (grouped['race_count'] * 100) * 100
    
    # Filter for significant samples
    grouped_filtered = grouped[grouped['race_count'] > 100].copy()
    
    # Sort for interesting finds
    grouped_sorted = grouped_filtered.sort_values(by=['course_div', 'distance', 'roi_pct'], ascending=[True, True, False])
    
    print("\n=== Top REALISTIC Profitable Patterns (Sort by ROI) ===")
    print(grouped_sorted.sort_values(by='roi_pct', ascending=False).head(20).to_string(index=False, float_format="%.2f"))

    grouped_sorted.to_csv(output_csv, index=False)
    print(f"\nFull realistic report saved to {output_csv}")

if __name__ == "__main__":
    analyze_course_suitability()
