import pandas as pd
import glob
import os
import json

# CONFIGURATION
RAW_DATA_PATH = 'data/*.json'
OUTPUT_DIR = 'data_processed'
OUTPUT_FILENAME = 'reddit_election_2025_cleaned.csv'
ELECTION_DATE = '2025-11-05'

def load_and_consolidate(path_pattern):
    """Loads all JSON files matching the pattern."""
    files = glob.glob(path_pattern)
    print(f"--> Found {len(files)} files to process.")
    
    all_comments = []
    for file in files:
        with open(file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    all_comments.append(data)
                except json.JSONDecodeError:
                    continue
                    
    if not all_comments:
        return pd.DataFrame()
        
    df = pd.DataFrame(all_comments)
    print(f"--> Loaded {len(df)} raw comments.")
    return df

def clean_data(df):
    """Performs deduplication, time formatting, and labeling."""
    print("--> Starting cleaning process...")
    
    # 1. Deduplicate
    df_clean = df.drop_duplicates(subset=['id'], keep='first').copy()
    print(f"    Rows after deduplication: {len(df_clean)}")
    
    # 2. Convert Timestamp
    # Using errors='coerce' to handle mixed formats safely
    df_clean['timestamp'] = pd.to_datetime(df_clean['created_utc'], errors='coerce')
    
    # Drop rows where timestamp conversion failed (if any)
    initial_len = len(df_clean)
    df_clean = df_clean.dropna(subset=['timestamp'])
    if len(df_clean) < initial_len:
        print(f"    Dropped {initial_len - len(df_clean)} rows with invalid timestamps.")

    df_clean['date'] = df_clean['timestamp'].dt.date
    
    # 3. Label Periods
    election_day = pd.to_datetime(ELECTION_DATE).date()
    
    def label_period(row_date):
        if row_date < election_day:
            return 'Pre-Election'
        elif row_date == election_day:
            return 'Election Day'
        else:
            return 'Post-Election'
            
    df_clean['period'] = df_clean['date'].apply(label_period)
    
    # 4. Filter Noise
    df_clean = df_clean[~df_clean['text'].isin(['[deleted]', '[removed]'])]
    
    # 5. Text Cleanup (remove newlines for CSV safety)
    df_clean['text'] = df_clean['text'].astype(str).str.replace('\n', ' ', regex=False)
    
    return df_clean

def main():
    # 1. Create output directory
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"--> Created directory: {OUTPUT_DIR}")

    # 2. Load Data
    df_raw = load_and_consolidate(RAW_DATA_PATH)
    
    if df_raw.empty:
        print("❌ ERROR: No data loaded. Check 'data/' folder.")
        return

    # 3. Clean Data
    try:
        df_final = clean_data(df_raw)
    except Exception as e:
        print(f"❌ ERROR during cleaning: {e}")
        return

    # 4. Save Data
    output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILENAME)
    df_final.to_csv(output_path, index=False)
    
    print("-" * 30)
    print("✅ SUCCESS!")
    print(f"File saved to: {output_path}")
    print(f"Total Rows: {len(df_final)}")
    print("-" * 30)

if __name__ == "__main__":
    main()
