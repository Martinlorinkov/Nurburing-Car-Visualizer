"""
MERGE MANUAL SPECS - Combine scraped data with manual specs
This merges Wikipedia scraped data with your manually entered specs
"""

import pandas as pd
import re

print("="*70)
print("📊 MERGE MANUAL SPECS WITH SCRAPED DATA")
print("="*70)

# Load the scraped data
print("\n[1/3] Loading scraped Wikipedia data...")
try:
    df = pd.read_csv('output/nurburgring_complete_data.csv')
    print(f"✅ Loaded {len(df)} cars from Wikipedia scraper")
except FileNotFoundError:
    print("❌ Error: output/nurburgring_complete_data.csv not found!")
    print("💡 Run scraper.py first to create this file")
    exit(1)

# Load manual specs
print("\n[2/3] Loading manual specs...")
try:
    manual_specs = pd.read_csv('manual_specs.csv')
    print(f"✅ Loaded {len(manual_specs)} manual specs")
except FileNotFoundError:
    print("❌ Error: manual_specs.csv not found!")
    print("💡 Make sure manual_specs.csv is in the same directory")
    exit(1)

# Function to clean vehicle names for matching
def clean_vehicle_name(name):
    """Clean vehicle name for better matching"""
    if pd.isna(name):
        return ""
    name = str(name).lower()
    # Remove brackets and content inside
    name = re.sub(r'\[.*?\]', '', name)
    name = re.sub(r'\(.*?\)', '', name)
    # Remove extra whitespace
    name = ' '.join(name.split())
    return name.strip()

# Clean both datasets
df['vehicle_clean_match'] = df['vehicle_clean'].apply(clean_vehicle_name)
manual_specs['vehicle_clean_match'] = manual_specs['vehicle_clean'].apply(clean_vehicle_name)

# Merge the data
print("\n[3/3] Merging data...")

merged_count = 0
updated_fields = {'hp': 0, 'weight_kg': 0, 'drivetrain': 0, 'engine_layout': 0, 'engine_config': 0}

for idx, manual_row in manual_specs.iterrows():
    vehicle_name = manual_row['vehicle_clean_match']
    
    # Find matching car in scraped data (try exact match first)
    matches = df[df['vehicle_clean_match'] == vehicle_name]
    
    # If no exact match, try partial matching
    if len(matches) == 0:
        # Try to find if the manual name is contained in scraped names
        matches = df[df['vehicle_clean_match'].str.contains(vehicle_name, na=False, regex=False)]
    
    # If still no match, try the other way around
    if len(matches) == 0:
        for df_idx, df_row in df.iterrows():
            if vehicle_name in df_row['vehicle_clean_match'] or df_row['vehicle_clean_match'] in vehicle_name:
                matches = df.loc[[df_idx]]
                break
    
    if len(matches) > 0:
        match_idx = matches.index[0]
        
        # Update with manual specs (overwrite scraped data)
        if pd.notna(manual_row.get('hp')):
            df.at[match_idx, 'hp'] = float(manual_row['hp'])
            updated_fields['hp'] += 1
        if pd.notna(manual_row.get('weight_kg')):
            df.at[match_idx, 'weight_kg'] = float(manual_row['weight_kg'])
            updated_fields['weight_kg'] += 1
        if pd.notna(manual_row.get('drivetrain')):
            df.at[match_idx, 'drivetrain'] = manual_row['drivetrain']
            updated_fields['drivetrain'] += 1
        if pd.notna(manual_row.get('engine_layout')):
            df.at[match_idx, 'engine_layout'] = manual_row['engine_layout']
            updated_fields['engine_layout'] += 1
        if pd.notna(manual_row.get('engine_config')):
            df.at[match_idx, 'engine_config'] = manual_row['engine_config']
            updated_fields['engine_config'] += 1
        
        merged_count += 1
        
        if merged_count <= 10:  # Show first 10 matches
            print(f"   ✓ Matched: {manual_row['vehicle_clean'][:50]}")
    else:
        print(f"   ✗ No match found for: {manual_row['vehicle_clean'][:50]}")

# Recalculate power-to-weight
df['power_to_weight'] = df.apply(
    lambda r: r['hp'] / r['weight_kg'] if pd.notna(r['hp']) and pd.notna(r['weight_kg']) and r['weight_kg'] > 0 else None,
    axis=1
)

# Drop the temporary matching column
df = df.drop('vehicle_clean_match', axis=1)

# Save merged data
df.to_csv('output/nurburgring_merged.csv', index=False)

print(f"\n✅ Successfully merged {merged_count} cars!")
print(f"\n📝 Fields updated:")
for field, count in updated_fields.items():
    print(f"   {field}: {count} cars updated")

print(f"\n{'='*70}")
print("📊 FINAL DATA COVERAGE")
print(f"{'='*70}")
print(f"Total cars: {len(df)}")
print(f"\n🔧 Data Coverage:")
print(f"  HP:           {df['hp'].notna().sum():4d} / {len(df):4d} ({df['hp'].notna().sum()/len(df)*100:5.1f}%)")
print(f"  Weight:       {df['weight_kg'].notna().sum():4d} / {len(df):4d} ({df['weight_kg'].notna().sum()/len(df)*100:5.1f}%)")
print(f"  Drivetrain:   {df['drivetrain'].notna().sum():4d} / {len(df):4d} ({df['drivetrain'].notna().sum()/len(df)*100:5.1f}%)")
print(f"  Eng Layout:   {df['engine_layout'].notna().sum():4d} / {len(df):4d} ({df['engine_layout'].notna().sum()/len(df)*100:5.1f}%)")
print(f"  Eng Config:   {df['engine_config'].notna().sum():4d} / {len(df):4d} ({df['engine_config'].notna().sum()/len(df)*100:5.1f}%)")
print(f"  Power/Weight: {df['power_to_weight'].notna().sum():4d} / {len(df):4d} ({df['power_to_weight'].notna().sum()/len(df)*100:5.1f}%)")

print(f"\n💾 Saved: output/nurburgring_merged.csv")

print(f"\n{'='*70}")
print("✅ SUCCESS!")
print(f"{'='*70}")
print("\n🎉 Your data is ready!")
print("\n📋 Next step:")
print("   python vis.py")
print("\nThis will create amazing interactive visualizations!")