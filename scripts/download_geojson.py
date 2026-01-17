import requests
import os
import json

url = "https://gist.githubusercontent.com/jbrobst/56c13bbbf9d97d187fea01ca62ea5112/raw/e388c4cae20aa53cb5090210a42ebb9b765c0a36/india_states.geojson"
output_path = "../assets/india_states.geojson"

# Ensure assets directory exists
os.makedirs("../assets", exist_ok=True)

print(f"Downloading GeoJSON from {url}...")
try:
    response = requests.get(url)
    response.raise_for_status()
    
    # Verify it's valid JSON
    data = response.json()
    
    with open(output_path, 'w') as f:
        json.dump(data, f)
        
    print(f"Successfully saved to {output_path}")
    print(f"Feature count: {len(data['features'])}")
    
except Exception as e:
    print(f"Error downloading: {e}")
