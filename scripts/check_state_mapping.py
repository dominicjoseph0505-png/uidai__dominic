import pandas as pd
import json

df = pd.read_csv('aadhar_analytics_data.csv', usecols=['state'], low_memory=False)
csv_states = set(df['state'].unique())

with open('assets/india_states.geojson', 'r') as f:
    geo_data = json.load(f)

geo_states = {f['properties'].get('ST_NM') for f in geo_data['features']}

print("--- Mismatches (CSV -> GeoJSON) ---")
mismatches = sorted(list(csv_states - geo_states))
for s in mismatches:
    print(f"'{s}'")
