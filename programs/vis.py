"""
ULTRA-INTERACTIVE NÜRBURGRING VISUALIZATIONS - IMPROVED VERSION
Graphs 1 and 7 have been fixed for clarity
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

print("="*60)
print("🏎️  LOADING DATA...")
print("="*60)

# Load the merged data
df = pd.read_csv('output/nurburgring_merged.csv')

print(f"\n✅ Loaded {len(df)} cars")
print(f"   HP coverage: {df['hp'].notna().sum()} / {len(df)} ({df['hp'].notna().sum()/len(df)*100:.1f}%)")
print(f"   Weight coverage: {df['weight_kg'].notna().sum()} / {len(df)} ({df['weight_kg'].notna().sum()/len(df)*100:.1f}%)")

# Create a version with only cars that have HP data for size-based plots
df_with_hp = df.dropna(subset=['hp']).copy()
df_with_hp['hp'] = df_with_hp['hp'].astype(float)

print("\n" + "="*60)
print("GENERATING INTERACTIVE GRAPHS")
print("="*60)
print("\nClose each graph window to see the next one...")
print("(Or click through them - they'll all stay open!)\n")

# ============================================================
# 1. IMPROVED: EVOLUTION OVER TIME (SCATTER WITH TRENDLINE)
# ============================================================
print("[1/10] 📈 Evolution of lap times over years (IMPROVED - clearer trend)...")

# Simple scatter plot with trendline - much clearer than animation
df_year = df.dropna(subset=['year', 'lap_time_sec']).copy()

# Only use HP for size if we have HP data, otherwise don't use size
if df_year['hp'].notna().sum() > 10:  # Only if we have enough HP data
    df_year_with_hp = df_year.dropna(subset=['hp']).copy()
    fig1 = px.scatter(df_year_with_hp,
                      x='year',
                      y='lap_time_sec',
                      color='manufacturer',
                      size='hp',
                      title='📈 Evolution of Nürburgring Lap Times Over Years (Faster = Lower)',
                      labels={'year': 'Model Year', 'lap_time_sec': 'Lap Time (seconds)'},
                      hover_data=['vehicle_clean', 'hp', 'weight_kg'],
                      trendline='lowess',
                      opacity=0.7)
else:
    # No HP data, just plot without size
    fig1 = px.scatter(df_year,
                      x='year',
                      y='lap_time_sec',
                      color='manufacturer',
                      title='📈 Evolution of Nürburgring Lap Times Over Years (Faster = Lower)',
                      labels={'year': 'Model Year', 'lap_time_sec': 'Lap Time (seconds)'},
                      hover_data=['vehicle_clean'],
                      trendline='lowess',
                      opacity=0.7)

# Add horizontal line for sub-7-minute barrier
fig1.add_hline(y=420, line_dash="dash", line_color="red", 
               annotation_text="7-minute barrier", annotation_position="right")

fig1.update_layout(
    height=700,
    showlegend=True,
    hovermode='closest'
)

fig1.show()

# ============================================================
# 2. TOP 30 FASTEST WITH DRIVETRAIN FILTER
# ============================================================
print("[2/10] 🏆 Top 30 fastest cars (with drivetrain filters)...")

top30 = df.nsmallest(30, 'lap_time_sec').copy()

fig2 = px.bar(top30,
              x='vehicle_clean',
              y='lap_time_sec',
              color='drivetrain',
              title='🏆 Top 30 Fastest Cars (Click Legend to Filter by Drivetrain!)',
              labels={'vehicle_clean': 'Vehicle', 'lap_time_sec': 'Lap Time (seconds)'},
              hover_data=['hp', 'weight_kg', 'year'])

fig2.update_layout(
    xaxis={'categoryorder': 'total ascending'},
    height=600,
    xaxis_tickangle=-45
)

fig2.show()

# ============================================================
# 3. HP vs LAP TIME WITH RANGE SLIDER
# ============================================================
print("[3/10] ⚡ HP vs Lap Time (with range slider)...")

df_hp_time = df_with_hp.dropna(subset=['lap_time_sec']).copy()

fig3 = px.scatter(df_hp_time,
                  x='hp',
                  y='lap_time_sec',
                  size='weight_kg',
                  color='drivetrain',
                  title='⚡ Horsepower vs Lap Time (Drag slider to zoom HP range!)',
                  labels={'hp': 'Horsepower', 'lap_time_sec': 'Lap Time (seconds)'},
                  hover_data=['vehicle_clean', 'year'],
                  trendline='ols')

fig3.update_xaxes(rangeslider_visible=True)
fig3.update_layout(height=700)

fig3.show()

# ============================================================
# 4. DRIVETRAIN BOX PLOT WITH STATS
# ============================================================
print("[4/10] 🔧 Drivetrain comparison (box plot with stats)...")

df_drivetrain = df.dropna(subset=['drivetrain', 'lap_time_sec']).copy()

fig4 = px.box(df_drivetrain,
              x='drivetrain',
              y='lap_time_sec',
              color='drivetrain',
              title='🔧 Lap Time Distribution by Drivetrain (Hover for statistics!)',
              labels={'drivetrain': 'Drivetrain', 'lap_time_sec': 'Lap Time (seconds)'},
              points='all')

# Add mean annotations
for drivetrain in df_drivetrain['drivetrain'].unique():
    subset = df_drivetrain[df_drivetrain['drivetrain'] == drivetrain]
    mean_time = subset['lap_time_sec'].mean()
    count = len(subset)
    
    fig4.add_annotation(
        x=drivetrain,
        y=mean_time,
        text=f"μ={mean_time:.1f}s (n={count})",
        showarrow=True,
        arrowhead=2
    )

fig4.update_layout(height=600)
fig4.show()

# ============================================================
# 5. 3D SCATTER (HP × WEIGHT × LAP TIME)
# ============================================================
print("[5/10] 🌐 3D visualization (HP × Weight × Lap Time - ROTATE IT!)...")

df_3d = df.dropna(subset=['hp', 'weight_kg', 'lap_time_sec']).copy()

fig5 = px.scatter_3d(df_3d,
                     x='hp',
                     y='weight_kg',
                     z='lap_time_sec',
                     color='manufacturer',
                     size='power_to_weight',
                     title='🌐 3D: HP × Weight × Lap Time (Click and drag to rotate!)',
                     labels={'hp': 'Horsepower', 'weight_kg': 'Weight (kg)', 'lap_time_sec': 'Lap Time (sec)'},
                     hover_data=['vehicle_clean', 'year'])

fig5.update_layout(height=800)
fig5.show()

# ============================================================
# 6. POWER-TO-WEIGHT WITH TRENDLINES
# ============================================================
print("[6/10] 💪 Power-to-weight ratio analysis...")

df_ptw = df.dropna(subset=['power_to_weight', 'lap_time_sec']).copy()

fig6 = px.scatter(df_ptw,
                  x='power_to_weight',
                  y='lap_time_sec',
                  color='engine_layout',
                  size='hp',
                  title='💪 Power-to-Weight Ratio vs Lap Time (By Engine Layout)',
                  labels={'power_to_weight': 'Power-to-Weight (HP/kg)', 'lap_time_sec': 'Lap Time (sec)'},
                  hover_data=['vehicle_clean', 'hp', 'weight_kg'],
                  trendline='ols',
                  facet_col='engine_layout')

fig6.update_layout(height=600)
fig6.show()

# ============================================================
# 7. IMPROVED: ENGINE CONFIG BAR CHART (CLEARER THAN VIOLIN)
# ============================================================
print("[7/10] 🏎️  Engine configuration comparison (IMPROVED - simpler bars)...")

df_engine = df.dropna(subset=['engine_config', 'lap_time_sec']).copy()

# Calculate average lap time by engine config
engine_avg = df_engine.groupby('engine_config').agg({
    'lap_time_sec': ['mean', 'count', 'std']
}).reset_index()
engine_avg.columns = ['engine_config', 'avg_lap_time', 'count', 'std']

# Only show configs with 3+ cars
engine_avg = engine_avg[engine_avg['count'] >= 3].sort_values('avg_lap_time')

fig7 = go.Figure()

# Add bars
fig7.add_trace(go.Bar(
    x=engine_avg['engine_config'],
    y=engine_avg['avg_lap_time'],
    error_y=dict(type='data', array=engine_avg['std']),
    text=[f"n={int(c)}" for c in engine_avg['count']],
    textposition='auto',
    marker=dict(
        color=engine_avg['avg_lap_time'],
        colorscale='RdYlGn_r',
        showscale=True,
        colorbar=dict(title="Avg Lap Time")
    ),
    hovertemplate='<b>%{x}</b><br>Avg: %{y:.1f}s<br>Count: %{text}<extra></extra>'
))

fig7.update_layout(
    title='🏎️  Average Lap Time by Engine Configuration (Lower = Faster)',
    xaxis_title='Engine Configuration',
    yaxis_title='Average Lap Time (seconds)',
    height=600,
    showlegend=False
)

fig7.show()

# ============================================================
# 8. MANUFACTURER RACE BAR CHART
# ============================================================
print("[8/10] 🏁 Manufacturer battle (animated race!)...")

# Get top manufacturers
top_manufacturers = df['manufacturer'].value_counts().head(10).index
df_mfr = df[df['manufacturer'].isin(top_manufacturers)].copy()
df_mfr = df_mfr.dropna(subset=['year', 'lap_time_sec'])

# Create animated bar chart
fig8 = px.bar(df_mfr.groupby(['year', 'manufacturer']).size().reset_index(name='count'),
              x='manufacturer',
              y='count',
              color='manufacturer',
              animation_frame='year',
              title='🏁 Manufacturer Competition Over Years (Press Play!)',
              labels={'count': 'Number of Cars', 'manufacturer': 'Manufacturer'})

fig8.update_layout(height=600, xaxis_tickangle=-45)
fig8.show()

# ============================================================
# 9. ENHANCED CORRELATION HEATMAP
# ============================================================
print("[9/10] 🔥 Correlation matrix (hover for values!)...")

# Select numeric columns for correlation
numeric_cols = ['lap_time_sec', 'hp', 'weight_kg', 'power_to_weight', 'year']
corr_df = df[numeric_cols].dropna()

correlation_matrix = corr_df.corr()

fig9 = px.imshow(correlation_matrix,
                 text_auto='.2f',
                 title='🔥 Correlation Matrix (Hover for details!)',
                 color_continuous_scale='RdBu_r',
                 aspect='auto')

fig9.update_layout(height=600, width=700)
fig9.show()

# ============================================================
# 10. MEGA DASHBOARD (6 SUBPLOTS IN ONE)
# ============================================================
print("[10/10] 📊 Comprehensive dashboard (6 graphs in 1!)...")

from plotly.subplots import make_subplots
import plotly.graph_objects as go

fig10 = make_subplots(
    rows=3, cols=2,
    subplot_titles=(
        'Lap Times Over Years',
        'HP Distribution',
        'Weight vs Lap Time',
        'Top 10 Fastest',
        'Drivetrain Split',
        'Power-to-Weight Trend'
    ),
    specs=[[{"type": "scatter"}, {"type": "histogram"}],
           [{"type": "scatter"}, {"type": "bar"}],
           [{"type": "pie"}, {"type": "scatter"}]]
)

# 1. Scatter: Year vs Lap Time
df_year2 = df.dropna(subset=['year', 'lap_time_sec'])
fig10.add_trace(
    go.Scatter(x=df_year2['year'], y=df_year2['lap_time_sec'], mode='markers', name='Lap Times'),
    row=1, col=1
)

# 2. Histogram: HP Distribution
fig10.add_trace(
    go.Histogram(x=df_with_hp['hp'], name='HP Distribution', nbinsx=30),
    row=1, col=2
)

# 3. Scatter: Weight vs Lap Time
df_weight = df.dropna(subset=['weight_kg', 'lap_time_sec'])
fig10.add_trace(
    go.Scatter(x=df_weight['weight_kg'], y=df_weight['lap_time_sec'], mode='markers', name='Weight'),
    row=2, col=1
)

# 4. Bar: Top 10 Fastest
top10 = df.nsmallest(10, 'lap_time_sec')
fig10.add_trace(
    go.Bar(x=top10['vehicle_clean'], y=top10['lap_time_sec'], name='Top 10'),
    row=2, col=2
)

# 5. Pie: Drivetrain Distribution
drivetrain_counts = df['drivetrain'].value_counts()
fig10.add_trace(
    go.Pie(labels=drivetrain_counts.index, values=drivetrain_counts.values, name='Drivetrain'),
    row=3, col=1
)

# 6. Scatter: Power-to-Weight
df_ptw2 = df.dropna(subset=['power_to_weight', 'lap_time_sec'])
fig10.add_trace(
    go.Scatter(x=df_ptw2['power_to_weight'], y=df_ptw2['lap_time_sec'], mode='markers', name='P/W'),
    row=3, col=2
)

fig10.update_layout(height=1200, showlegend=False, title_text="📊 MEGA DASHBOARD - All Key Metrics")
fig10.show()

print("\n" + "="*60)
print("✅ COMPLETE!")
print("="*60)
print("\nAll 10 interactive graphs are now open!")
print("\n🔧 IMPROVEMENTS:")
print("  • Graph 1: Changed from confusing animation to clear scatter + trendline")
print("  • Graph 7: Changed from violin plots to simple bar chart with averages")
print("\nYou can:")
print("  • Zoom, pan, and interact with each graph")
print("  • Use sliders to filter data")
print("  • Click legend items to hide/show categories")
print("  • Hover over data points for details")
print("\n💡 Tip: Keep windows open to compare graphs side-by-side!")