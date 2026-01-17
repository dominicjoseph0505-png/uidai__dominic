import os
import zipfile
import pandas as pd
import glob

# Configuration
BASE_DIR = r"c:\Users\DELL\OneDrive\Attachments\uidai"
CACHE_DIR = os.path.join(BASE_DIR, "data_cache")

FILES = {
    "enrolment": "api_data_aadhar_enrolment.zip",
    "biometric": "api_data_aadhar_biometric.zip",
    "demographic": "api_data_aadhar_demographic.zip"
}

def extract_and_load():
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)
        print(f"Created cache directory: {CACHE_DIR}")

    loaded_data = {}

    for key, filename in FILES.items():
        zip_path = os.path.join(BASE_DIR, filename)
        if not os.path.exists(zip_path):
            print(f"WARNING: File not found: {zip_path}")
            continue
        
        print(f"\nProcessing {filename}...")
        try:
            with zipfile.ZipFile(zip_path, 'r') as z:
                # Extract all to cache
                z.extractall(CACHE_DIR)
                
                # Find CSVs extracted from this zip
                # This logic assumes the zip contains files that unique to it or we just process all new files
                # A better way is to check the file list in the zip
                file_names = z.namelist()
                csv_files = [f for f in file_names if f.endswith('.csv')]
                
                if not csv_files:
                    print(f"  No CSV files found in {filename}")
                    continue
                
                # Load the first CSV found (assuming one main file per zip for now)
                # If multiple, we might need to merge or store a list
                for csv_file in csv_files:
                    full_path = os.path.join(CACHE_DIR, csv_file)
                    print(f"  Loading {csv_file}...")
                    try:
                        df = pd.read_csv(full_path)
                        loaded_data[key] = df
                        print(f"  Loaded {key} data: {df.shape}")
                        print("  Columns:", df.columns.tolist())
                        print(df.head(2))
                    except Exception as e:
                        print(f"  Error loading CSV {csv_file}: {e}")

        except zipfile.BadZipFile:
            print(f"ERROR: Bad zip file: {zip_path}")
        except Exception as e:
            print(f"ERROR processing {filename}: {e}")

    return loaded_data

if __name__ == "__main__":
    data = extract_and_load()
    if not data:
        print("\nNo data loaded.")
