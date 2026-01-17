import pandas as pd

try:
    df = pd.read_csv('aadhar_analytics_data.csv', low_memory=False)
    df['date'] = pd.to_datetime(df['date'])
    
    print("--- INSIGHTS REPORT ---")
    
    # 1. Broad Trends
    total_enrol = df['Total_Enrolment'].sum()
    total_bio = df['Total_Biometric'].sum()
    total_demo = df['Total_Demographic'].sum()
    
    print(f"Total Activity: {total_enrol:,.0f} Enrolments, {total_bio:,.0f} Bio Updates, {total_demo:,.0f} Demo Updates")
    
    # 2. Top Performing States
    top_states = df.groupby('state')['Total_Enrolment'].sum().sort_values(ascending=False).head(3)
    print("\nTop 3 States for Enrolment:")
    for state, count in top_states.items():
        print(f"  - {state}: {count:,.0f}")
        
    # 3. Peak Activity Time
    monthly = df.groupby('Month')[['Total_Enrolment']].sum()
    peak_month = monthly['Total_Enrolment'].idxmax()
    peak_val = monthly['Total_Enrolment'].max()
    print(f"\nPeak Activity Month: {peak_month} ({peak_val:,.0f} enrolments)")
    
    # 4. Age Group Analysis (using raw columns sum)
    # Summing columns from the cleaning script
    age_0_5 = df['age_0_5'].sum()
    age_18_plus = df['age_18_greater'].sum()
    print(f"\nDemographics: {age_0_5:,.0f} children (0-5) vs {age_18_plus:,.0f} adults (18+)")
    
    # 5. Anomalies (Simple high-volume spike detection)
    daily = df.groupby('date')['Total_Enrolment'].sum()
    mean = daily.mean()
    std = daily.std()
    spikes = daily[daily > mean + 3*std]
    
    print(f"\nPotential Anomalies (Days with >3x StdDev Activity): {len(spikes)} days found.")
    if not spikes.empty:
        print(f"  - Max Spike: {spikes.idxmax().date()} with {spikes.max():,.0f} enrolments")

except Exception as e:
    print(f"Error: {e}")
