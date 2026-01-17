import pandas as pd
import numpy as np
import json
import os
import datetime

# Attempt imports for ML/Plotting
try:
    from sklearn.ensemble import IsolationForest
    from sklearn.linear_model import LinearRegression
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("scikit-learn not found. Using simple fallbacks.")

def create_notebook_structure():
    return {
        "cells": [],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {
                    "name": "ipython",
                    "version": 3
                },
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.8.5"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

def add_markdown_cell(nb, source):
    nb["cells"].append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in source.split('\n')]
    })

def add_code_cell(nb, source):
    nb["cells"].append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in source.split('\n')]
    })

def perform_analysis():
    print("Loading data for analysis...")
    try:
        df = pd.read_csv('aadhar_analytics_data.csv')
    except FileNotFoundError:
        print("Data file not found!")
        return

    df['date'] = pd.to_datetime(df['date'])
    
    # 1. Summary Stats
    total_enrol = df['Total_Enrolment'].sum()
    total_dates = df['date'].nunique()
    print(f"Analysis Period: {df['date'].min().date()} to {df['date'].max().date()}")
    print(f"Total Enrolments: {total_enrol}")
    
    # 2. Daily Trends
    daily = df.groupby('date')[['Total_Enrolment']].sum().reset_index()
    daily = daily.sort_values('date')
    
    # 3. Anomaly Detection fallback
    anomalies = []
    if SKLEARN_AVAILABLE:
        model = IsolationForest(contamination=0.01, random_state=42)
        daily['anomaly'] = model.fit_predict(daily[['Total_Enrolment']])
        anomalies = daily[daily['anomaly'] == -1]
    else:
        # Simple IQR
        q1 = daily['Total_Enrolment'].quantile(0.25)
        q3 = daily['Total_Enrolment'].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        anomalies = daily[(daily['Total_Enrolment'] < lower) | (daily['Total_Enrolment'] > upper)]
    
    print(f"Detected {len(anomalies)} anomalies in daily trends.")

    # 4. Forecast fallback
    forecast = []
    if SKLEARN_AVAILABLE:
        daily['ordinal'] = daily['date'].map(datetime.datetime.toordinal)
        reg = LinearRegression()
        reg.fit(daily[['ordinal']], daily['Total_Enrolment'])
        # Predict next 30 days
        last_ord = daily['ordinal'].max()
        future_ords = np.array([[last_ord + i] for i in range(1, 31)])
        preds = reg.predict(future_ords)
        forecast = preds.tolist()
    else:
        # Simple Moving Average of last 7 days
        avg = daily['Total_Enrolment'].tail(7).mean()
        forecast = [avg] * 30
    
    print(f"Forecast for next 30 days generated (Mean forecast: {np.mean(forecast):.2f})")

    # Generate Notebook JSON
    nb = create_notebook_structure()
    add_markdown_cell(nb, "# UIDAI Data Analysis\nAuto-generated analysis of Aadhaar Enrolment trends.")
    add_code_cell(nb, "import pandas as pd\nimport plotly.express as px\n\ndf = pd.read_csv('aadhar_analytics_data.csv')\ndf.head()")
    add_markdown_cell(nb, "## Daily Trends")
    add_code_cell(nb, "fig = px.line(df.groupby('date')['Total_Enrolment'].sum().reset_index(), x='date', y='Total_Enrolment')\nfig.show()")
    add_markdown_cell(nb, "## Anomaly Detection Results")
    add_code_cell(nb, f"# Anomalies detected: {len(anomalies)}\nprint('Anomalies found at dates:', {anomalies['date'].dt.strftime('%Y-%m-%d').tolist()})")
    
    with open('analysis.ipynb', 'w') as f:
        json.dump(nb, f, indent=2)
    print("analysis.ipynb created successfully.")

if __name__ == "__main__":
    perform_analysis()
