import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from io import StringIO
import numpy as np

# Create output folder (still saves CSV)
if not os.path.exists('output'):
    os.makedirs('output')

def time_to_seconds(time_str):
    """Converts MM:SS.ms strings into total float seconds."""
    if pd.isna(time_str):
        return None
    clean_str = re.sub(r'\[.*?\]|\(.*?\)', '', str(time_str)).strip()
    try:
        if ':' in clean_str:
            parts = clean_str.split(':')
            minutes = int(parts[0])
            seconds = float(re.search(r'(\d+\.?\d*)', parts[1]).group(1))
            return (minutes * 60) + seconds
    except:
        return None

def extract_hp(text):
    """Extract horsepower from notes."""
    if pd.isna(text):
        return None
    match = re.search(r'(\d{3,4})\s*(hp|bhp|ps|kw)', str(text).lower())
    if match:
        val = int(match.group(1))
        if 'kw' in match.group(0):
            val = int(val * 1.34)
        return val
    return None

def extract_weight(text):
    """Extract weight in kg from notes."""
    if pd.isna(text):
        return None
    # Look for weight in kg
    match = re.search(r'(\d{3,4})\s*kg', str(text).lower())
    if match:
        return int(match.group(1))
    # Look for weight in lbs and convert
    match = re.search(r'(\d{3,4})\s*lb', str(text).lower())
    if match:
        return int(int(match.group(1)) * 0.453592)
    return None

def extract_drivetrain(text):
    """Extract drivetrain type (AWD, RWD, FWD)."""
    if pd.isna(text):
        return None
    text_lower = str(text).lower()
    if 'awd' in text_lower or 'all-wheel' in text_lower or '4wd' in text_lower:
        return 'AWD'
    elif 'rwd' in text_lower or 'rear-wheel' in text_lower:
        return 'RWD'
    elif 'fwd' in text_lower or 'front-wheel' in text_lower:
        return 'FWD'
    return None

def extract_manufacturer(vehicle_name):
    """Extract manufacturer from vehicle name."""
    if pd.isna(vehicle_name):
        return None
    # Common manufacturers
    manufacturers = ['Porsche', 'Mercedes', 'BMW', 'Audi', 'Ferrari', 'Lamborghini', 
                    'McLaren', 'Nissan', 'Honda', 'Toyota', 'Chevrolet', 'Ford',
                    'Dodge', 'Koenigsegg', 'Pagani', 'Bugatti', 'Aston Martin',
                    'Lotus', 'Jaguar', 'Maserati', 'Alfa Romeo', 'Lexus', 'Acura']
    
    for mfr in manufacturers:
        if mfr.lower() in str(vehicle_name).lower():
            return mfr
    return 'Other'

# --- DATA ACQUISITION ---
print("Connecting to Wikipedia...")
url = "https://en.wikipedia.org/wiki/List_of_N%C3%BCrburgring_Nordschleife_lap_times"
headers = {'User-Agent': 'Mozilla/5.0'}
response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, 'html.parser')

# Get all tables
table_html_list = soup.find_all('table', {'class': 'wikitable'})
tables = [pd.read_html(StringIO(str(t)))[0] for t in table_html_list]
df = tables[0].copy()

# Clean column names
df.columns = [c.lower().replace(' ', '_').replace('(', '').replace(')', '') for c in df.columns]

# --- DATA CLEANING & ENGINEERING ---
print("Cleaning data and engineering features...")
df['lap_time_sec'] = df['time'].apply(time_to_seconds)

# Find notes column
note_cols = [c for c in df.columns if 'note' in c or 'additional' in c]
if note_cols:
    notes_col = note_cols[0]
    df['hp'] = df[notes_col].apply(extract_hp)
    df['weight_kg'] = df[notes_col].apply(extract_weight)
    df['drivetrain'] = df[notes_col].apply(extract_drivetrain)
else:
    df['hp'] = None
    df['weight_kg'] = None
    df['drivetrain'] = None

# Extract manufacturer
df['manufacturer'] = df['vehicle'].apply(extract_manufacturer)

# Extract year
if 'year' not in df.columns:
    potential_year_cols = [c for c in df.columns if 'year' in c or 'date' in c]
    if potential_year_cols:
        df = df.rename(columns={potential_year_cols[0]: 'year'})

df['year'] = pd.to_numeric(df['year'].astype(str).str.extract('(\d{4})')[0], errors='coerce')

# Calculate power-to-weight ratio
df['power_to_weight'] = df.apply(
    lambda row: row['hp'] / row['weight_kg'] if pd.notna(row['hp']) and pd.notna(row['weight_kg']) and row['weight_kg'] > 0 else None,
    axis=1
)

# Drop rows without lap times
df = df.dropna(subset=['lap_time_sec'])
df = df.drop_duplicates(subset='vehicle')

print(f"\nData Summary:")
print(f"Total cars: {len(df)}")
print(f"Cars with HP data: {df['hp'].notna().sum()}")
print(f"Cars with weight data: {df['weight_kg'].notna().sum()}")
print(f"Cars with drivetrain data: {df['drivetrain'].notna().sum()}")
print(f"Year range: {df['year'].min():.0f} - {df['year'].max():.0f}")

# --- INTERACTIVE VISUALIZATIONS (POPUP WINDOWS) ---
print("\n" + "="*60)
print("GENERATING INTERACTIVE GRAPHS")
print("="*60)
print("\nClose each graph window to see the next one...")
print("(Or click through them - they'll all stay open!)\n")

# 1. Evolution of lap times over years
print("[1/9] Evolution of lap times over years...")
fig1 = px.scatter(df, 
                  x='year', 
                  y='lap_time_sec',
                  hover_data=['vehicle', 'hp', 'weight_kg', 'drivetrain'],
                  trendline='lowess',
                  title='Evolution of Nürburgring Lap Times Over Years',
                  labels={'year': 'Model Year', 'lap_time_sec': 'Lap Time (seconds)'},
                  color='manufacturer',
                  opacity=0.7)
fig1.update_layout(height=600)
fig1.show()

# 2. Top 20 Fastest Cars
print("[2/9] Top 20 fastest cars...")
top_20 = df.nsmallest(20, 'lap_time_sec')
fig2 = px.bar(top_20.sort_values('lap_time_sec'),
              x='lap_time_sec',
              y='vehicle',
              orientation='h',
              title='Top 20 Fastest Production Cars at Nürburgring',
              labels={'lap_time_sec': 'Lap Time (seconds)', 'vehicle': 'Vehicle'},
              color='lap_time_sec',
              color_continuous_scale='Viridis_r',
              hover_data=['year', 'hp', 'weight_kg', 'drivetrain'])
fig2.update_layout(height=700, showlegend=False)
fig2.show()

# 3. HP vs Lap Time correlation
df_hp = df.dropna(subset=['hp', 'lap_time_sec'])
if len(df_hp) > 0:
    print("[3/9] HP vs lap time correlation...")
    fig3 = px.scatter(df_hp,
                      x='hp',
                      y='lap_time_sec',
                      color='drivetrain',
                      size='year',
                      hover_data=['vehicle', 'weight_kg', 'manufacturer'],
                      title='Horsepower vs Lap Time',
                      labels={'hp': 'Horsepower', 'lap_time_sec': 'Lap Time (seconds)'},
                      trendline='ols',
                      opacity=0.7)
    fig3.update_layout(height=600)
    fig3.show()

# 4. Drivetrain comparison
df_dt = df.dropna(subset=['drivetrain'])
if len(df_dt) > 0:
    print("[4/9] Drivetrain comparison...")
    fig4 = px.box(df_dt,
                  x='drivetrain',
                  y='lap_time_sec',
                  color='drivetrain',
                  title='Lap Time Distribution by Drivetrain Type',
                  labels={'drivetrain': 'Drivetrain', 'lap_time_sec': 'Lap Time (seconds)'},
                  points='all',
                  hover_data=['vehicle', 'hp', 'year'])
    fig4.update_layout(height=600)
    fig4.show()

# 5. Weight vs Lap Time
df_wt = df.dropna(subset=['weight_kg', 'lap_time_sec'])
if len(df_wt) > 0:
    print("[5/9] Weight vs lap time...")
    fig5 = px.scatter(df_wt,
                      x='weight_kg',
                      y='lap_time_sec',
                      color='drivetrain',
                      size='hp',
                      hover_data=['vehicle', 'year', 'manufacturer'],
                      title='Weight vs Lap Time',
                      labels={'weight_kg': 'Weight (kg)', 'lap_time_sec': 'Lap Time (seconds)'},
                      trendline='ols',
                      opacity=0.7)
    fig5.update_layout(height=600)
    fig5.show()

# 6. Power-to-Weight Ratio vs Lap Time
df_pw = df.dropna(subset=['power_to_weight', 'lap_time_sec'])
if len(df_pw) > 0:
    print("[6/9] Power-to-weight ratio...")
    fig6 = px.scatter(df_pw,
                      x='power_to_weight',
                      y='lap_time_sec',
                      color='drivetrain',
                      hover_data=['vehicle', 'hp', 'weight_kg', 'year'],
                      title='Power-to-Weight Ratio vs Lap Time',
                      labels={'power_to_weight': 'Power-to-Weight (HP/kg)', 'lap_time_sec': 'Lap Time (seconds)'},
                      trendline='ols',
                      opacity=0.7)
    fig6.update_layout(height=600)
    fig6.show()

# 7. Manufacturer Performance
print("[7/9] Manufacturer performance...")
df_mfr = df[df['manufacturer'] != 'Other'].groupby('manufacturer').agg({
    'lap_time_sec': 'mean',
    'vehicle': 'count'
}).reset_index()
df_mfr = df_mfr[df_mfr['vehicle'] >= 3]  # Only manufacturers with 3+ cars
df_mfr = df_mfr.sort_values('lap_time_sec')

fig7 = px.bar(df_mfr,
              x='manufacturer',
              y='lap_time_sec',
              title='Average Lap Time by Manufacturer (Min. 3 cars)',
              labels={'manufacturer': 'Manufacturer', 'lap_time_sec': 'Average Lap Time (seconds)'},
              color='lap_time_sec',
              color_continuous_scale='RdYlGn_r',
              hover_data=['vehicle'])
fig7.update_layout(height=600, xaxis_tickangle=-45)
fig7.show()

# 8. Correlation Matrix
print("[8/9] Correlation matrix...")
corr_cols = ['lap_time_sec', 'hp', 'weight_kg', 'power_to_weight', 'year']
df_corr = df[corr_cols].dropna()

if len(df_corr) > 10:
    correlation_matrix = df_corr.corr()
    
    fig8 = go.Figure(data=go.Heatmap(
        z=correlation_matrix.values,
        x=correlation_matrix.columns,
        y=correlation_matrix.columns,
        colorscale='RdBu',
        zmid=0,
        text=correlation_matrix.values.round(2),
        texttemplate='%{text}',
        textfont={"size": 12},
        colorbar=dict(title="Correlation")
    ))
    
    fig8.update_layout(
        title='Correlation Matrix: Lap Time Factors',
        height=600,
        width=700
    )
    fig8.show()
    
    print("\nCorrelation with Lap Time:")
    print(correlation_matrix['lap_time_sec'].sort_values())

# 9. Comprehensive Dashboard
print("[9/9] Comprehensive dashboard...")

# Create subplots
fig_dash = make_subplots(
    rows=2, cols=2,
    subplot_titles=('HP vs Lap Time', 'Weight vs Lap Time', 
                   'Drivetrain Distribution', 'Yearly Trend'),
    specs=[[{'type': 'scatter'}, {'type': 'scatter'}],
           [{'type': 'bar'}, {'type': 'scatter'}]]
)

# HP vs Lap Time
df_hp_clean = df.dropna(subset=['hp', 'lap_time_sec'])
fig_dash.add_trace(
    go.Scatter(x=df_hp_clean['hp'], y=df_hp_clean['lap_time_sec'],
               mode='markers', name='HP vs Time',
               text=df_hp_clean['vehicle'],
               marker=dict(size=8, opacity=0.6)),
    row=1, col=1
)

# Weight vs Lap Time
df_wt_clean = df.dropna(subset=['weight_kg', 'lap_time_sec'])
fig_dash.add_trace(
    go.Scatter(x=df_wt_clean['weight_kg'], y=df_wt_clean['lap_time_sec'],
               mode='markers', name='Weight vs Time',
               text=df_wt_clean['vehicle'],
               marker=dict(size=8, opacity=0.6, color='orange')),
    row=1, col=2
)

# Drivetrain counts
dt_counts = df['drivetrain'].value_counts()
fig_dash.add_trace(
    go.Bar(x=dt_counts.index, y=dt_counts.values, name='Drivetrain',
           marker=dict(color=['red', 'blue', 'green'][:len(dt_counts)])),
    row=2, col=1
)

# Yearly trend
yearly_avg = df.groupby('year')['lap_time_sec'].mean().reset_index()
fig_dash.add_trace(
    go.Scatter(x=yearly_avg['year'], y=yearly_avg['lap_time_sec'],
               mode='lines+markers', name='Yearly Avg',
               line=dict(color='purple', width=3)),
    row=2, col=2
)

fig_dash.update_xaxes(title_text="Horsepower", row=1, col=1)
fig_dash.update_xaxes(title_text="Weight (kg)", row=1, col=2)
fig_dash.update_xaxes(title_text="Drivetrain", row=2, col=1)
fig_dash.update_xaxes(title_text="Year", row=2, col=2)

fig_dash.update_yaxes(title_text="Lap Time (s)", row=1, col=1)
fig_dash.update_yaxes(title_text="Lap Time (s)", row=1, col=2)
fig_dash.update_yaxes(title_text="Count", row=2, col=1)
fig_dash.update_yaxes(title_text="Lap Time (s)", row=2, col=2)

fig_dash.update_layout(height=800, showlegend=False,
                      title_text="Nürburgring Lap Time Analysis Dashboard")
fig_dash.show()

# --- EXPORT DATA ---
df.to_csv('output/nurburgring_cleaned.csv', index=False)

print("\n" + "="*60)
print("ANALYSIS COMPLETE!")
print("="*60)
print("\n✓ All graphs have been displayed in interactive windows!")
print("✓ Data saved to: output/nurburgring_cleaned.csv")
print("\nYou can:")
print("  • Zoom, pan, and interact with the graphs")
print("  • Save individual graphs using the camera icon")
print("  • Close windows or keep them open")
print("\nTip: All graph windows remain interactive until you close them!")