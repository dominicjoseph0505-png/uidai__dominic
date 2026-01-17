import dash
from dash import dcc, html, Input, Output, State

import plotly.express as px
import pandas as pd
import json
import os
import numpy as np
import ai_engine


# Load Data
DATA_PATH = "data/aadhar_analytics_data.csv"
try:
    df = pd.read_csv(DATA_PATH, low_memory=False)
    df['date'] = pd.to_datetime(df['date'])
    # Ensure sorted by date for trend lines
    df = df.sort_values('date')
except Exception as e:
    print(f"Error loading data: {e}")
    # Create dummy data for structure if file missing
    dates = pd.date_range("2025-01-01", periods=100)
    df = pd.DataFrame({
        'date': dates,
        'state': ['Data Missing']*100,
        'district': ['Data Missing']*100,
        'Total_Enrolment': [0]*100,
        'Total_Biometric': [0]*100,
        'Total_Demographic': [0]*100
    })

# Initialize App
app = dash.Dash(__name__, title="UIDAI Analytics")
server = app.server

# Options for filters
def get_state_options():
    try:
        states = sorted(df['state'].unique().astype(str))
        return [{'label': s, 'value': s} for s in states if s.lower() != 'nan']
    except:
        return []

state_options = get_state_options()

# --- Load GeoJSON and Prepare Data for Map ---
try:
    with open('assets/india_states.geojson', 'r') as f:
        india_geojson = json.load(f)
except:
    india_geojson = None

# Robust State Mapping (Normalizing CSV names to GeoJSON names)
state_corrections = {
    'Uttaranchal': 'Uttarakhand',
    'Telengana': 'Telangana',
    'Andaman & Nicobar Islands': 'Andaman & Nicobar Island',
    'Orissa': 'Odisha',
    'Pondicherry': 'Puducherry',
    'West Bangal': 'West Bengal',
    'Westbengal': 'West Bengal',
    'West Bengli': 'West Bengal',
    'Delhi': 'NCT of Delhi',
    'Jammu And Kashmir': 'Jammu & Kashmir',
    'Dadra And Nagar Haveli': 'Dadra and Nagar Haveli and Daman and Diu',
    'Daman And Diu': 'Dadra and Nagar Haveli and Daman and Diu'
}

df['state'] = df['state'].replace(state_corrections)
# Re-generate options after correction
state_options = get_state_options()



# ------------------------------------------------------------------------------
# App Layout
# ------------------------------------------------------------------------------

# Layout
app.layout = html.Div([
    # Store data for callbacks
    dcc.Store(id='memory-output'),
    # Sidebar
    html.Div([
        html.H2("UIDAI Insights", style={'color': 'white', 'textAlign': 'center', 'marginBottom': '30px'}),
        
        html.Div([
            html.Label("Select State:", style={'color': '#cbd5e0', 'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='state-filter',
                options=state_options,
                placeholder="Select a State",
                className='dropdown-dark',
                style={'color': '#333'}
            ),
        ], style={'marginBottom': '20px'}),
        
        html.Div([
            html.Label("Select District:", style={'color': '#cbd5e0', 'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='district-filter',
                placeholder="Select a District",
                 style={'color': '#333'}
            ),
        ], style={'marginBottom': '20px'}),
        
        html.Div([
            html.Label("Date Range:", style={'color': '#cbd5e0', 'fontWeight': 'bold'}),
            dcc.DatePickerRange(
                id='date-picker',
                min_date_allowed=df['date'].min(),
                max_date_allowed=df['date'].max(),
                start_date=df['date'].min(),
                end_date=df['date'].max(),
                style={'width': '100%'}
            ),
        ], style={'marginBottom': '40px'}),
        
        html.Div([
            html.P("Analytics Platform v1.2", style={'color': '#718096', 'fontSize': '0.8rem', 'textAlign': 'center'})
        ], style={'marginTop': 'auto'})
        
    ], className='sidebar'),
    
    # Main Content
    html.Div([
        # Header
        html.Div([
            html.H1("Aadhaar Enrolment & Update Dashboard", className='header-title'),
            html.P("Real-time insights and predictive analytics for the Aadhaar ecosystem.", className='header-subtitle')
        ], style={'marginBottom': '30px'}),
        
        # Loading Wrapper for Main Stats
        dcc.Loading(type="circle", children=[

            # Metrics Row
            html.Div([
                html.Div([
                    html.H3("Total Enrolments", className="metric-label"),
                    html.P(id="metric-enrolment", className="metric-value")
                ], className="metric-card", style={'background': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'}),
                
                html.Div([
                    html.H3("Biometric Updates", className="metric-label"),
                    html.P(id="metric-bio", className="metric-value")
                ], className="metric-card", style={'background': 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 99%, #fecfef 100%)', 'color': '#333'}),
                
                html.Div([
                    html.H3("Demographic Updates", className="metric-label"),
                    html.P(id="metric-demo", className="metric-value")
                ], className="metric-card", style={'background': 'linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%)', 'color': '#333'})
            ], className="metrics-container"),

            # AI Summary Card
            html.Div([
                dcc.Markdown(id='ai-summary-content', style={'color': '#2d3748', 'fontSize': '1.1rem'})
            ], className='graph-card', style={'marginBottom': '20px', 'minHeight': '150px', 'borderLeft': '5px solid #667eea', 'height': 'auto'}),
            
            # Row 1: Trends & Forecast
            html.Div([
                html.Div([
                    html.H4("Enrolment Trends", style={'marginBottom': '10px'}),
                    dcc.Graph(id='trend-graph', style={'height': '350px'})
                ], className='graph-card', style={'flex': 2, 'marginRight': '20px'}),
                html.Div([
                    html.H4("30-Day Forecast", style={'marginBottom': '10px'}),
                    dcc.Graph(id='forecast-graph', style={'height': '350px'})
                ], className='graph-card', style={'flex': 1})
            ], style={'display': 'flex', 'flexWrap': 'wrap', 'marginTop': '20px'}),
            
            # Row 2: Heatmap & Comparison
            html.Div([
                html.Div([
                     html.H4("Regional Density", style={'marginBottom': '10px'}),
                    dcc.Graph(id='state-heatmap', style={'height': '350px'})
                ], className='graph-card', style={'flex': 1, 'marginRight': '20px'}),
                html.Div([
                     html.H4("Update Types", style={'marginBottom': '10px'}),
                    dcc.Graph(id='update-comparison', style={'height': '350px'})
                ], className='graph-card', style={'flex': 1})
            ], style={'display': 'flex', 'flexWrap': 'wrap', 'marginTop': '20px'}),
            
            # Row 3: Anomaly Detection
            html.Div([
                html.Div([
                    html.H4("Anomaly Detection Insights", style={'marginBottom': '10px'}),
                    html.P("Red points indicate outliers significantly deviant from normal patterns.", style={'color': '#718096'}),
                    dcc.Graph(id='anomaly-graph', style={'height': '350px'})
                ], className='graph-card')
            ], style={'marginTop': '20px'})
        ])
        
    ], className='content')
])

# Callbacks
@app.callback(
    Output('district-filter', 'options'),
    Input('state-filter', 'value')
)
def set_districts(selected_state):
    if not selected_state:
        # Prevent loading thousands of districts initially creates lag
        return [] 
    try:
        filtered = df[df['state'] == selected_state]
        districts = sorted(filtered['district'].unique().astype(str))
        return [{'label': d, 'value': d} for d in districts if d.lower() != 'nan']
    except Exception as e:
        print(f"Error updating districts: {e}")
        return []

@app.callback(
    [Output('metric-enrolment', 'children'),
     Output('metric-bio', 'children'),
     Output('metric-demo', 'children'),
     Output('ai-summary-content', 'children'),
     Output('trend-graph', 'figure'),
     Output('forecast-graph', 'figure'),
     Output('state-heatmap', 'figure'),
     Output('update-comparison', 'figure'),
     Output('anomaly-graph', 'figure')],
    [Input('state-filter', 'value'),
     Input('district-filter', 'value'),
     Input('date-picker', 'start_date'),
     Input('date-picker', 'end_date')]
)
def update_dashboard(state, district, start_date, end_date):
    # Filter Data
    try:
        mask = (df['date'] >= start_date) & (df['date'] <= end_date)
        dff = df.loc[mask].copy()
        
        if state:
            dff = dff[dff['state'] == state]
        if district:
            dff = dff[dff['district'] == district]
            
        if dff.empty:
            empty_fig = go.Figure()
            empty_fig.update_layout(title="No Data Available for Selection")
            return "0", "0", "0", "No Data", empty_fig, empty_fig, empty_fig, empty_fig, empty_fig
        
        # Metrics
        total_enrol = dff['Total_Enrolment'].sum()
        total_bio = dff['Total_Biometric'].sum()
        total_demo = dff['Total_Demographic'].sum()

        # Generate AI Narrative
        region_label = state if state else "National"
        if district: region_label = f"{district}, {state}"
        ai_report = ai_engine.generate_narrative(dff, region_label)

        
        # 1. Trend Graph
        daily_trends = dff.groupby('date')[['Total_Enrolment']].sum().reset_index()
        fig_trend = px.line(daily_trends, x='date', y='Total_Enrolment', 
                            color_discrete_sequence=['#5a67d8'])
        fig_trend.update_layout(template='plotly_white', margin=dict(l=20, r=20, t=30, b=20))
        
        # 2. Forecast Graph
        if len(daily_trends) > 2:
            daily_trends['ordinal'] = daily_trends['date'].apply(lambda x: x.toordinal())
            z = np.polyfit(daily_trends['ordinal'], daily_trends['Total_Enrolment'], 1)
            p = np.poly1d(z)
            
            future_dates = [daily_trends['date'].max() + pd.Timedelta(days=x) for x in range(1, 31)]
            future_ordinal = [d.toordinal() for d in future_dates]
            future_vals = p(future_ordinal)
            # Clip negative predictions
            future_vals = np.maximum(future_vals, 0)
            
            forecast_df = pd.DataFrame({'date': future_dates, 'Forecast': future_vals})
            fig_forecast = px.line(forecast_df, x='date', y='Forecast',
                                   color_discrete_sequence=['#ed8936'])
            fig_forecast.update_traces(line=dict(dash='dash'))
        else:
            fig_forecast = go.Figure()
            fig_forecast.update_layout(title="Not enough data")
        fig_forecast.update_layout(template='plotly_white', margin=dict(l=20, r=20, t=30, b=20))

        # 3. Heatmap (Choropleth or Bar)
        if state:
            # District Heatmap (stay as Bar for now as we don't have district geojson)
            heatmap_data = dff.groupby('district')[['Total_Enrolment']].sum().reset_index()
            fig_heatmap = px.bar(heatmap_data, x='district', y='Total_Enrolment', 
                                 title=f'{state} Districts', color='Total_Enrolment',
                                 color_continuous_scale='Viridis')
        else:
            # State Heatmap (Choropleth)
            heatmap_data = dff.groupby('state')[['Total_Enrolment']].sum().reset_index()
            
            if india_geojson:
                fig_heatmap = px.choropleth(
                    heatmap_data,
                    geojson=india_geojson,
                    locations='state',
                    featureidkey="properties.ST_NM",
                    color='Total_Enrolment',
                    color_continuous_scale='Viridis',
                    range_color=(0, heatmap_data['Total_Enrolment'].max()),
                    title="State-wise Enrolment Density",
                    template='plotly_white'
                )
                fig_heatmap.update_geos(fitbounds="locations", visible=False)
                fig_heatmap.update_layout(margin={"r":0,"t":30,"l":0,"b":0})
            else:
                # Fallback
                fig_heatmap = px.bar(heatmap_data, x='state', y='Total_Enrolment', 
                                     title='State-wise (Map Unavailable)', color='Total_Enrolment',
                                     color_continuous_scale='Viridis')
        
        fig_heatmap.update_layout(template='plotly_white')

        # 4. Comparison
        comp_data = pd.DataFrame({
            'Type': ['Biometric', 'Demographic'],
            'Count': [total_bio, total_demo]
        })
        fig_comp = px.pie(comp_data, names='Type', values='Count', 
                          color_discrete_sequence=['#4299e1', '#9f7aea'], hole=0.5)
        fig_comp.update_layout(template='plotly_white', margin=dict(l=20, r=20, t=30, b=20))
        
        # 5. Anomaly (IQR)
        if len(daily_trends) > 5:
            q1 = daily_trends['Total_Enrolment'].quantile(0.25)
            q3 = daily_trends['Total_Enrolment'].quantile(0.75)
            iqr = q3 - q1
            upper = q3 + 1.5 * iqr
            lower = q1 - 1.5 * iqr
            daily_trends['Status'] = daily_trends['Total_Enrolment'].apply(lambda x: 'Anomaly' if x > upper or x < lower else 'Normal')
            
            # Only plot if we have anomalies or data
            fig_anomaly = px.scatter(daily_trends, x='date', y='Total_Enrolment', color='Status',
                                     color_discrete_map={'Anomaly': '#e53e3e', 'Normal': '#4299e1'})
        else:
            fig_anomaly = go.Figure()
        fig_anomaly.update_layout(template='plotly_white', margin=dict(l=20, r=20, t=30, b=20))

        return (f"{total_enrol:,.0f}", f"{total_bio:,.0f}", f"{total_demo:,.0f}", ai_report, 
                fig_trend, fig_forecast, fig_heatmap, fig_comp, fig_anomaly)
    except Exception as e:
        print(f"Error in callback: {e}")
        empty = go.Figure()
        return "Error", "Error", "Error", "Error Generating Report", empty, empty, empty, empty, empty

if __name__ == '__main__':
    app.run(debug=True, port=8050)
