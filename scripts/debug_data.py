import pandas as pd

try:
    df = pd.read_csv('aadhar_analytics_data.csv', low_memory=False)
    print("Data loaded. Shape:", df.shape)
    
    # Check District column for weird values
    districts = df['district'].astype(str).unique()
    print("\nTotal Unique Districts:", len(districts))
    
    numeric_districts = [d for d in districts if d.isdigit()]
    print("Numeric Districts found:", numeric_districts[:20])
    
    # Check States
    states = df['state'].astype(str).unique()
    print("\nStates:", states)
    
    # Check Enrolment Sum
    print("\nTotal Enrolment:", df['Total_Enrolment'].sum())
    
    # Check why so many zeros
    zeros = (df['Total_Enrolment'] == 0).sum()
    print(f"Rows with 0 Enrolment: {zeros} out of {len(df)}")

except Exception as e:
    print(f"Error: {e}")
