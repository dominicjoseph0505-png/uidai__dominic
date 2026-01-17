import pandas as pd
import glob
import os

# Configuration
BASE_DIR = r"c:\Users\DELL\OneDrive\Attachments\uidai"
CACHE_DIR = os.path.join(BASE_DIR, "data_cache")
PROCESSED_FILE = os.path.join(BASE_DIR, "aadhar_analytics_data.csv")

def load_and_concat(folder_pattern):
    """Loads all CSVs matching the pattern and concatenates them."""
    search_path = os.path.join(CACHE_DIR, folder_pattern, "*.csv")
    files = glob.glob(search_path)
    
    if not files:
        print(f"No files found for pattern: {search_path}")
        return pd.DataFrame()
    
    dfs = []
    for f in files:
        try:
            df = pd.read_csv(f)
            dfs.append(df)
        except Exception as e:
            print(f"Error reading {f}: {e}")
            
    if not dfs:
        return pd.DataFrame()
        
    return pd.concat(dfs, ignore_index=True)

def clean_data():
    print("Loading data...")
    
    # Load all 3 datasets
    df_enrol = load_and_concat("api_data_aadhar_enrolment")
    df_bio = load_and_concat("api_data_aadhar_biometric")
    df_demo = load_and_concat("api_data_aadhar_demographic")
    
    print(f"Raw Counts -> Enrolment: {len(df_enrol)}, Biometric: {len(df_bio)}, Demographic: {len(df_demo)}")
    
    # Standardize columns for merging
    # Keys: date, state, district (ignoring pincode for aggregation to reduce sparsity)
    
    # Process each dataset to clean and filter
    clean_dfs = []
    for df in [df_enrol, df_bio, df_demo]:
        if df.empty: 
            clean_dfs.append(df)
            continue
            
        # Ensure standard casing
        df['state'] = df['state'].astype(str).str.strip().str.title()
        df['district'] = df['district'].astype(str).str.strip().str.title()
        
        # Remove special characters
        df['district'] = df['district'].str.replace(r'[?*]', '', regex=True).str.strip()
        
        # Filter out invalid districts (numeric values)
        # Note: We must reassign df to apply the filter
        df = df[~df['district'].str.match(r'^\d+$')]
        
        # Parse Dates
        df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
        df = df.dropna(subset=['date'])
        
        # Ensure numeric columns
        numeric_cols = df.columns.drop(['date', 'state', 'district', 'pincode'], errors='ignore')
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
        clean_dfs.append(df)
    
    df_enrol, df_bio, df_demo = clean_dfs

    # Aggregate by Date, State, District before merging to handle Pincode-level splitting
    print("Aggregating data by District...")
    
    # Enrolment Aggregation
    if not df_enrol.empty:
        df_enrol_agg = df_enrol.groupby(['date', 'state', 'district']).sum(numeric_only=True).reset_index()
        # Drop pincode if it became a sum, or it was dropped by numeric_only if not numeric. 
        # Actually pincode might be numeric, so we should explicitly drop it before groupby or exclude it.
        # Safe way: select specific columns to sum
        enrol_cols = ['age_0_5', 'age_5_17', 'age_18_greater']
        df_enrol_agg = df_enrol.groupby(['date', 'state', 'district'])[enrol_cols].sum().reset_index()
    else:
        df_enrol_agg = pd.DataFrame(columns=['date', 'state', 'district', 'age_0_5', 'age_5_17', 'age_18_greater'])

    # Biometric Aggregation
    if not df_bio.empty:
        bio_cols = ['bio_age_5_17', 'bio_age_17_']  # Note schema had trailing underscore
        # Check actual columns from inspection: 'bio_age_17_'
        # Be robust to column names from inspection
        available_cols = df_bio.columns.tolist()
        cols_to_sum = [c for c in bio_cols if c in available_cols]
        df_bio_agg = df_bio.groupby(['date', 'state', 'district'])[cols_to_sum].sum().reset_index()
    else:
        df_bio_agg = pd.DataFrame(columns=['date', 'state', 'district', 'bio_age_5_17', 'bio_age_17_'])

    # Demographic Aggregation
    if not df_demo.empty:
        demo_cols = ['demo_age_5_17', 'demo_age_17_']
        available_cols = df_demo.columns.tolist()
        cols_to_sum = [c for c in demo_cols if c in available_cols]
        df_demo_agg = df_demo.groupby(['date', 'state', 'district'])[cols_to_sum].sum().reset_index()
    else:
        df_demo_agg = pd.DataFrame(columns=['date', 'state', 'district', 'demo_age_5_17', 'demo_age_17_'])
        
    print("Merging datasets...")
    # Merge Enrol + Bio
    df_merged = pd.merge(df_enrol_agg, df_bio_agg, on=['date', 'state', 'district'], how='outer')
    # Merge result + Demo
    df_merged = pd.merge(df_merged, df_demo_agg, on=['date', 'state', 'district'], how='outer')
    
    # Fill NaNs with 0
    df_merged.fillna(0, inplace=True)
    
    # Feature Engineering
    print("Engineering features...")
    df_merged['Total_Enrolment'] = df_merged['age_0_5'] + df_merged['age_5_17'] + df_merged['age_18_greater']
    df_merged['Total_Biometric'] = df_merged['bio_age_5_17'] + df_merged.get('bio_age_17_', 0)
    df_merged['Total_Demographic'] = df_merged['demo_age_5_17'] + df_merged.get('demo_age_17_', 0)
    
    # Time periods
    df_merged['Month'] = df_merged['date'].dt.strftime('%Y-%m')
    df_merged['Year'] = df_merged['date'].dt.year
    
    # Verify
    print("Final Data Shape:", df_merged.shape)
    print(df_merged.head())
    
    # Save
    df_merged.to_csv(PROCESSED_FILE, index=False)
    print(f"Saved processed data to {PROCESSED_FILE}")

if __name__ == "__main__":
    clean_data()
