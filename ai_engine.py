import pandas as pd
import numpy as np

def generate_narrative(df, state_name="All India"):
    """
    Generates a natural language summary based on the filtered dataframe.
    """
    if df.empty:
        return "No data available for the current selection."
    
    # 1. Volume Analysis
    total_enrol = df['Total_Enrolment'].sum()
    total_bio = df['Total_Biometric'].sum()
    
    daily = df.groupby('date')['Total_Enrolment'].sum()
    if len(daily) > 1:
        # Use linear regression to determine trend direction and magnitude
        x = np.arange(len(daily))
        y = daily.values
        slope, intercept = np.polyfit(x, y, 1)
        
        # Calculate trend-based growth
        start_trend = intercept
        end_trend = slope * (len(daily) - 1) + intercept
        
        # Avoid division by zero and handle negative trend starts from regression
        if start_trend <= 0.1: 
             growth_pct = 100.0 if end_trend > start_trend else 0.0
        else:
            growth_pct = ((end_trend - start_trend) / start_trend) * 100
        
        # Cap percentage between 0 and 100 (magnitude)
        display_pct = min(abs(growth_pct), 100.0)
        
        if abs(slope) < 0.05:
            trend_str = "Enrolment volumes have remained stable over the period."
        elif growth_pct > 0:
            trend_str = f"Enrolments have increased by ~{display_pct:.1f}% over the selected period."
        else:
            trend_str = f"Enrolments have decreased by ~{display_pct:.1f}% over the selected period."
    else:
        trend_str = "Insufficient data for trend analysis."

    # 3. Top Performer
    if 'district' in df.columns and len(df['district'].unique()) > 1:
        top_dist = df.groupby('district')['Total_Enrolment'].sum().idxmax()
        top_val = df.groupby('district')['Total_Enrolment'].sum().max()
        performer_str = f"**{top_dist}** is the top performing district ({top_val:,.0f} enrolments)."
    else:
        performer_str = "Data represents a single district or region."

    # 4. Anomaly Check
    mean = daily.mean()
    std = daily.std()
    anomalies = daily[daily > mean + 2*std]
    if not anomalies.empty:
        anomaly_str = f"⚠️ Detected **{len(anomalies)} days** with unusually high activity (>{mean+2*std:.0f} enrolments)."
    else:
        anomaly_str = "✅ Operations are stable with no significant volume anomalies detected."

    # 5. Recommendation
    if total_bio > total_enrol * 5:
        rec_str = "💡 **Insight**: Update volume is massive. Prioritize staffing for biometric update counters over new enrolment stations."
    else:
        rec_str = "💡 **Insight**: Balanced mix of new enrolments and updates."

    # Safe State Name
    region = state_name if state_name else "All India"

    markdown_report = f"""
### 🤖 AI Executive Summary: {region}

*   **Traffic Overview**: The region processed **{total_enrol:,.0f}** new enrolments and **{total_bio:,.0f}** biometric updates.
*   **Trend Dynamics**: {trend_str}
*   **Key Drivers**: {performer_str}
*   **Operational Health**: {anomaly_str}

> {rec_str}
    """
    return markdown_report
