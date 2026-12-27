"""
ROBUST SCRAPER - Handles different Wikipedia table formats
"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import time
from io import StringIO
import os

if not os.path.exists('output'):
    os.makedirs('output')

def time_to_seconds(time_str):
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

def extract_car_specs_from_wikipedia(car_url):
    if not car_url or pd.isna(car_url):
        return {}
    
    if car_url.startswith('/wiki/'):
        car_url = 'https://en.wikipedia.org' + car_url
    
    try:
        response = requests.get(car_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        specs = {}
        infobox = soup.find('table', {'class': 'infobox'})
        
        if not infobox:
            return specs
        
        rows = infobox.find_all('tr')
        
        for row in rows:
            th = row.find('th')
            td = row.find('td')
            
            if not th or not td:
                continue
            
            label = th.get_text().strip().lower()
            value = td.get_text().strip()
            
            # POWER
            if 'power' in label or 'horsepower' in label:
                hp_match = re.search(r'(\d{2,4})\s*(hp|ps|bhp|kw)', value.lower())
                if hp_match:
                    hp = int(hp_match.group(1))
                    unit = hp_match.group(2)
                    if unit == 'kw':
                        hp = int(hp * 1.34)
                    elif unit == 'ps':
                        hp = int(hp * 0.9863)
                    specs['hp'] = hp
            
            # WEIGHT
            if 'weight' in label or 'mass' in label:
                weight_match = re.search(r'(\d{3,4})\s*kg', value.lower())
                if weight_match:
                    specs['weight_kg'] = int(weight_match.group(1))
                else:
                    weight_match = re.search(r'(\d{3,5})\s*lb', value.lower())
                    if weight_match:
                        specs['weight_kg'] = int(int(weight_match.group(1)) * 0.453592)
            
            # DRIVETRAIN & ENGINE LAYOUT
            if 'layout' in label or 'drivetrain' in label or 'drive' in label:
                value_lower = value.lower()
                
                if 'awd' in value_lower or 'all-wheel' in value_lower or '4wd' in value_lower:
                    specs['drivetrain'] = 'AWD'
                elif 'rwd' in value_lower or 'rear-wheel' in value_lower:
                    specs['drivetrain'] = 'RWD'
                elif 'fwd' in value_lower or 'front-wheel' in value_lower:
                    specs['drivetrain'] = 'FWD'
                
                if 'front-engine' in value_lower:
                    specs['engine_layout'] = 'Front'
                elif 'mid-engine' in value_lower or 'mid-mounted' in value_lower:
                    specs['engine_layout'] = 'Mid'
                elif 'rear-engine' in value_lower:
                    specs['engine_layout'] = 'Rear'
                
                if 'rmr' in value_lower:
                    specs['engine_layout'] = 'Mid'
                    specs['drivetrain'] = 'RWD'
                elif 'fmr' in value_lower:
                    specs['engine_layout'] = 'Front'
                    specs['drivetrain'] = 'RWD'
                elif 'rer' in value_lower:
                    specs['engine_layout'] = 'Rear'
                    specs['drivetrain'] = 'RWD'
            
            # ENGINE
            if 'engine' in label and 'layout' not in label:
                engine_size_match = re.search(r'(\d+\.\d+)\s*l', value.lower())
                if engine_size_match:
                    specs['engine_size_L'] = float(engine_size_match.group(1))
                
                if 'v12' in value.lower():
                    specs['cylinders'] = 12
                    specs['engine_config'] = 'V12'
                elif 'v10' in value.lower():
                    specs['cylinders'] = 10
                    specs['engine_config'] = 'V10'
                elif 'v8' in value.lower():
                    specs['cylinders'] = 8
                    specs['engine_config'] = 'V8'
                elif 'v6' in value.lower():
                    specs['cylinders'] = 6
                    specs['engine_config'] = 'V6'
                elif 'flat-6' in value.lower() or 'boxer-6' in value.lower():
                    specs['cylinders'] = 6
                    specs['engine_config'] = 'Flat-6'
                elif 'i6' in value.lower() or 'inline-6' in value.lower():
                    specs['cylinders'] = 6
                    specs['engine_config'] = 'I6'
                elif 'i4' in value.lower() or 'inline-4' in value.lower():
                    specs['cylinders'] = 4
                    specs['engine_config'] = 'I4'
        
        time.sleep(0.3)
        return specs
        
    except Exception as e:
        return {}

def extract_manufacturer(vehicle_name):
    if pd.isna(vehicle_name):
        return None
    manufacturers = ['Porsche', 'Mercedes', 'BMW', 'Audi', 'Ferrari', 'Lamborghini', 
                    'McLaren', 'Nissan', 'Honda', 'Toyota', 'Chevrolet', 'Ford',
                    'Dodge', 'Koenigsegg', 'Pagani', 'Bugatti', 'Aston Martin',
                    'Lotus', 'Jaguar', 'Maserati', 'Alfa Romeo', 'Lexus', 'Acura',
                    'Volkswagen', 'Subaru', 'Mazda', 'Tesla', 'Rimac', 'Renault']
    
    for mfr in manufacturers:
        if mfr.lower() in str(vehicle_name).lower():
            return mfr
    return 'Other'

print("="*70)
print("🏎️  ROBUST NÜRBURGRING SCRAPER")
print("="*70)

print("\n[1/4] Downloading table...")
url = "https://en.wikipedia.org/wiki/List_of_N%C3%BCrburgring_Nordschleife_lap_times"

try:
    response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=15)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    table_html_list = soup.find_all('table', {'class': 'wikitable'})
    main_table = table_html_list[0]
    
    # Method 1: Try to get links from HTML
    print("   Method 1: Extracting links from HTML...")
    data = []
    rows = main_table.find_all('tr')[1:]
    links_found = 0
    
    for row in rows:
        cells = row.find_all(['td', 'th'])
        if len(cells) < 2:
            continue
        
        row_data = {}
        vehicle_cell = cells[0]
        
        row_data['vehicle'] = vehicle_cell.get_text().strip()
        
        # Try multiple ways to find links
        link = None
        
        # Try 1: Direct <a> tag
        link = vehicle_cell.find('a')
        
        # Try 2: Look in all descendants
        if not link:
            link = vehicle_cell.find_all('a')
            if link:
                link = link[0]
        
        # Try 3: Check if there's a link anywhere in the cell
        if not link:
            all_links = vehicle_cell.find_all('a', href=True)
            if all_links:
                # Get first link that goes to /wiki/ and not special pages
                for l in all_links:
                    href = l.get('href', '')
                    if href.startswith('/wiki/') and ':' not in href:
                        link = l
                        break
        
        if link and link.get('href'):
            href = link.get('href')
            # Only accept proper wiki article links
            if href.startswith('/wiki/') and ':' not in href:
                row_data['wiki_link'] = href
                links_found += 1
            else:
                row_data['wiki_link'] = None
        else:
            row_data['wiki_link'] = None
        
        for i, cell in enumerate(cells[1:], 1):
            row_data[f'col_{i}'] = cell.get_text().strip()
        
        data.append(row_data)
    
    print(f"   ✅ Found {links_found} links in {len(data)} rows")
    
    df_links = pd.DataFrame(data)
    
    # Method 2: Get table with pandas
    print("   Method 2: Getting table data with pandas...")
    tables = [pd.read_html(StringIO(str(t)))[0] for t in table_html_list]
    df = tables[0].copy()
    df.columns = [c.lower().replace(' ', '_').replace('(', '').replace(')', '') for c in df.columns]
    
    # Merge links
    df['wiki_link'] = df_links['wiki_link']
    
    print(f"   ✅ Final: {len(df)} cars, {df['wiki_link'].notna().sum()} with links")
    
    if df['wiki_link'].notna().sum() == 0:
        print("\n   ❌ NO LINKS FOUND!")
        print("   🔍 Let's check what the HTML looks like...")
        
        # Debug: show first row HTML
        first_row = rows[0]
        first_cell = first_row.find_all(['td', 'th'])[0]
        print(f"\n   First cell HTML:")
        print(f"   {str(first_cell)[:500]}")
        
        print("\n   💡 The Wikipedia table structure may have changed.")
        print("   💡 Continuing anyway - will use data from main.py's method...")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Clean data
print("\n[2/4] Cleaning data...")
df['lap_time_sec'] = df['time'].apply(time_to_seconds)

if 'year' not in df.columns:
    potential_year_cols = [c for c in df.columns if 'year' in c or 'date' in c]
    if potential_year_cols:
        df = df.rename(columns={potential_year_cols[0]: 'year'})

df['year'] = pd.to_numeric(df['year'].astype(str).str.extract(r'(\d{4})')[0], errors='coerce')
df['vehicle_clean'] = df['vehicle'].astype(str).apply(lambda x: re.sub(r'\[.*?\]', '', x).strip())
df['manufacturer'] = df['vehicle_clean'].apply(extract_manufacturer)
df = df.dropna(subset=['lap_time_sec'])
df = df.drop_duplicates(subset='vehicle')

print(f"✅ Cleaned {len(df)} cars")

# If no links, try to construct them from vehicle names
if df['wiki_link'].notna().sum() == 0:
    print("\n   🔧 No links found - trying to construct them from vehicle names...")
    
    def construct_wiki_link(vehicle_name):
        """Try to construct a Wikipedia link from vehicle name"""
        if pd.isna(vehicle_name):
            return None
        
        # Clean the name
        name = re.sub(r'\[.*?\]', '', str(vehicle_name)).strip()
        
        # Replace spaces with underscores
        name = name.replace(' ', '_')
        
        # Basic cleaning
        name = name.replace('(', '').replace(')', '')
        
        return f'/wiki/{name}'
    
    df['wiki_link'] = df['vehicle'].apply(construct_wiki_link)
    print(f"   ✅ Constructed {df['wiki_link'].notna().sum()} potential links")

# Scrape
print(f"\n[3/4] Scraping {df['wiki_link'].notna().sum()} car pages...")

df['hp'] = None
df['weight_kg'] = None
df['drivetrain'] = None
df['engine_layout'] = None
df['engine_size_L'] = None
df['cylinders'] = None
df['engine_config'] = None

scraped = 0
success = 0
total = df['wiki_link'].notna().sum()

if total > 0:
    print(f"⏱️  Estimated time: ~{total * 0.3 / 60:.1f} minutes\n")
    
    for idx, row in df.iterrows():
        if pd.notna(row['wiki_link']):
            scraped += 1
            
            if scraped % 25 == 0 or scraped == 1:
                print(f"   [{scraped:3d}/{total}] {scraped/total*100:5.1f}% - {row['vehicle_clean'][:45]}")
            
            specs = extract_car_specs_from_wikipedia(row['wiki_link'])
            
            if specs:
                success += 1
                for key, val in specs.items():
                    if val is not None:
                        df.at[idx, key] = val
    
    print(f"\n✅ Complete! Scraped: {scraped}, Found specs: {success}")
else:
    print("❌ No links to scrape!")

# Calculate
df['power_to_weight'] = df.apply(
    lambda r: r['hp'] / r['weight_kg'] if pd.notna(r['hp']) and pd.notna(r['weight_kg']) and r['weight_kg'] > 0 else None,
    axis=1
)

# Summary
print(f"\n{'='*70}")
print("📊 RESULTS")
print(f"{'='*70}")
print(f"Total cars: {len(df)}")
print(f"\n🔧 Data Coverage:")
print(f"  HP:           {df['hp'].notna().sum():4d} / {len(df):4d} ({df['hp'].notna().sum()/len(df)*100:5.1f}%)")
print(f"  Weight:       {df['weight_kg'].notna().sum():4d} / {len(df):4d} ({df['weight_kg'].notna().sum()/len(df)*100:5.1f}%)")
print(f"  Drivetrain:   {df['drivetrain'].notna().sum():4d} / {len(df):4d} ({df['drivetrain'].notna().sum()/len(df)*100:5.1f}%)")
print(f"  Eng Layout:   {df['engine_layout'].notna().sum():4d} / {len(df):4d} ({df['engine_layout'].notna().sum()/len(df)*100:5.1f}%)")

# Save
df.to_csv('output/nurburgring_complete_data.csv', index=False)
print(f"\n💾 Saved: output/nurburgring_complete_data.csv")

print(f"\n{'='*70}")
if success > 0:
    print("✅ SUCCESS!")
else:
    print("⚠️  WARNING: No specs were scraped!")
    print("\n💡 The Wikipedia table may have changed structure.")
    print("💡 Try running debug_scraper.py to see what's happening.")
print(f"{'='*70}")