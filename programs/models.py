"""
model.py
--------
Run this once and the showcase opens in your browser automatically.

    python model.py

It reads your scraped CSVs, merges the manual specs below,
picks the top 10, writes the HTML, and opens it. Done.
"""

import pandas as pd
import re, json, os, webbrowser

# ── OUTPUT PATH ──────────────────────────────────────────────────────────────
OUTPUT_FILE = 'output/nurburgring_showcase.html'
os.makedirs('output', exist_ok=True)

# ── MANUAL SPECS ─────────────────────────────────────────────────────────────
# Add / edit cars here. These fill gaps the scraper misses.
# Keys must loosely match the vehicle names in your Wikipedia CSV.
SPECS = {
    'Mercedes-AMG One':                         {'hp': 1063, 'weight_kg': 1695, 'drivetrain': 'AWD',  'engine_layout': 'Mid',   'engine_config': 'V6'},
    'Porsche 911 GT2 RS (991.2)':               {'hp': 700,  'weight_kg': 1470, 'drivetrain': 'RWD',  'engine_layout': 'Rear',  'engine_config': 'Flat-6'},
    'Manthey Porsche 911 GT3 RS':               {'hp': 520,  'weight_kg': 1430, 'drivetrain': 'RWD',  'engine_layout': 'Rear',  'engine_config': 'Flat-6'},
    'Lamborghini Aventador SVJ':                {'hp': 770,  'weight_kg': 1525, 'drivetrain': 'AWD',  'engine_layout': 'Mid',   'engine_config': 'V12'},
    'Porsche 911 GT2 RS MR':                    {'hp': 700,  'weight_kg': 1470, 'drivetrain': 'RWD',  'engine_layout': 'Rear',  'engine_config': 'Flat-6'},
    'Mercedes-AMG GT Black Series':             {'hp': 720,  'weight_kg': 1520, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'V8'},
    'Porsche 918 Spyder':                       {'hp': 887,  'weight_kg': 1674, 'drivetrain': 'AWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'Lamborghini Huracán Performante':          {'hp': 640,  'weight_kg': 1382, 'drivetrain': 'AWD',  'engine_layout': 'Mid',   'engine_config': 'V10'},
    'Porsche 911 GT3 RS (992)':                 {'hp': 525,  'weight_kg': 1450, 'drivetrain': 'RWD',  'engine_layout': 'Rear',  'engine_config': 'Flat-6'},
    'Radical SR8 LM':                           {'hp': 360,  'weight_kg': 650,  'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'Ferrari 488 Pista':                        {'hp': 710,  'weight_kg': 1280, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'McLaren P1':                               {'hp': 903,  'weight_kg': 1490, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'Lamborghini Huracán Evo':                  {'hp': 640,  'weight_kg': 1422, 'drivetrain': 'AWD',  'engine_layout': 'Mid',   'engine_config': 'V10'},
    'Porsche 911 GT3 (992)':                    {'hp': 510,  'weight_kg': 1418, 'drivetrain': 'RWD',  'engine_layout': 'Rear',  'engine_config': 'Flat-6'},
    'Nissan GT-R Nismo':                        {'hp': 600,  'weight_kg': 1740, 'drivetrain': 'AWD',  'engine_layout': 'Front', 'engine_config': 'V6'},
    'McLaren 720S':                             {'hp': 710,  'weight_kg': 1283, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'Porsche 911 GT3 (991.2)':                  {'hp': 500,  'weight_kg': 1430, 'drivetrain': 'RWD',  'engine_layout': 'Rear',  'engine_config': 'Flat-6'},
    'Ferrari 458 Italia':                       {'hp': 570,  'weight_kg': 1380, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'Chevrolet Corvette ZR1 (C7)':              {'hp': 755,  'weight_kg': 1635, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'V8'},
    'Porsche 911 Turbo S (992)':                {'hp': 650,  'weight_kg': 1640, 'drivetrain': 'AWD',  'engine_layout': 'Rear',  'engine_config': 'Flat-6'},
    'Lamborghini Aventador LP750-4 SV':         {'hp': 750,  'weight_kg': 1525, 'drivetrain': 'AWD',  'engine_layout': 'Mid',   'engine_config': 'V12'},
    'Mercedes-AMG GT R Pro':                    {'hp': 585,  'weight_kg': 1555, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'V8'},
    'Porsche 911 GT3 (997.2)':                  {'hp': 450,  'weight_kg': 1395, 'drivetrain': 'RWD',  'engine_layout': 'Rear',  'engine_config': 'Flat-6'},
    'Ferrari 812 Superfast':                    {'hp': 800,  'weight_kg': 1630, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'V12'},
    'McLaren 765LT':                            {'hp': 765,  'weight_kg': 1339, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'BMW M4 CSL':                               {'hp': 543,  'weight_kg': 1625, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'I6'},
    'Lamborghini Gallardo LP570-4 Superleggera':{'hp': 570,  'weight_kg': 1340, 'drivetrain': 'AWD',  'engine_layout': 'Mid',   'engine_config': 'V10'},
    'Chevrolet Corvette Z06 (C7)':              {'hp': 650,  'weight_kg': 1598, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'V8'},
    'Ferrari F8 Tributo':                       {'hp': 710,  'weight_kg': 1330, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'McLaren 600LT':                            {'hp': 600,  'weight_kg': 1247, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'Porsche Cayman GT4 RS':                    {'hp': 500,  'weight_kg': 1415, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'Flat-6'},
    'Lamborghini Huracán STO':                  {'hp': 640,  'weight_kg': 1339, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V10'},
    'Ferrari 488 GTB':                          {'hp': 670,  'weight_kg': 1370, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'McLaren 570S':                             {'hp': 570,  'weight_kg': 1313, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'BMW M2 CS':                                {'hp': 450,  'weight_kg': 1550, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'I6'},
    'Audi R8 V10 Plus':                         {'hp': 610,  'weight_kg': 1555, 'drivetrain': 'AWD',  'engine_layout': 'Mid',   'engine_config': 'V10'},
    'Nissan GT-R (R35)':                        {'hp': 565,  'weight_kg': 1740, 'drivetrain': 'AWD',  'engine_layout': 'Front', 'engine_config': 'V6'},
    'Porsche 718 Cayman GT4':                   {'hp': 420,  'weight_kg': 1420, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'Flat-6'},
    'Ferrari 458 Speciale':                     {'hp': 605,  'weight_kg': 1290, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'Mercedes-AMG GT R':                        {'hp': 585,  'weight_kg': 1555, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'V8'},
    'Ford Mustang Shelby GT500':                {'hp': 760,  'weight_kg': 1995, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'V8'},
    'Ferrari 430 Scuderia':                     {'hp': 510,  'weight_kg': 1250, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'McLaren 650S':                             {'hp': 641,  'weight_kg': 1330, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'V8'},
    'BMW M5 CS':                                {'hp': 635,  'weight_kg': 1900, 'drivetrain': 'AWD',  'engine_layout': 'Front', 'engine_config': 'V8'},
    'Audi R8 V10':                              {'hp': 540,  'weight_kg': 1595, 'drivetrain': 'AWD',  'engine_layout': 'Mid',   'engine_config': 'V10'},
    'Ferrari F12berlinetta':                    {'hp': 740,  'weight_kg': 1630, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'V12'},
    'Porsche Cayman GT4':                       {'hp': 385,  'weight_kg': 1340, 'drivetrain': 'RWD',  'engine_layout': 'Mid',   'engine_config': 'Flat-6'},
    'BMW M2 Competition':                       {'hp': 410,  'weight_kg': 1550, 'drivetrain': 'RWD',  'engine_layout': 'Front', 'engine_config': 'I6'},
    'Porsche 911 Carrera (991)':                {'hp': 370,  'weight_kg': 1380, 'drivetrain': 'RWD',  'engine_layout': 'Rear',  'engine_config': 'Flat-6'},
}

# ── DESCRIPTIONS ─────────────────────────────────────────────────────────────
DESCRIPTIONS = {
    'mercedes-amg one':
        "The road-legal Formula 1 car. Built around the W05 championship powertrain, "
        "the AMG ONE demolished the Nürburgring production record. Its F1-derived engine "
        "spins to 11,000rpm alongside electric motors at all four wheels.",
    'gt2 rs mr':
        "The Manthey Racing Package transforms the GT2 RS with aero components and chassis "
        "tuning from Porsche's own motorsport division. 700hp through the rear wheels only. "
        "It held the outright production record for years.",
    'gt2 rs':
        "700 horsepower through the rear wheels alone. Porsche's most extreme 911 is a "
        "direct descendant of the racing programme, built as a weapon for drivers who find "
        "AWD too forgiving.",
    'aventador svj':
        "The last naturally aspirated V12 to hold the production car record. ALA 2.0 active "
        "aerodynamics redirect airflow in milliseconds. No turbos, no hybrid — just 770hp "
        "of pure combustion fury to 8,500rpm.",
    'gt black series':
        "AMG's most extreme road car before the ONE. Its flat-plane crank V8 screams to "
        "7,200rpm while a massive active rear wing generates 400kg of downforce. GT3 racing "
        "DNA in a road-legal package.",
    'manthey':
        "Manthey Racing's factory-approved upgrades transform the GT3 RS into an outright "
        "racecar for the road. The result is a production-car lap time that rivals dedicated "
        "track machines costing three times as much.",
    '918 spyder':
        "The hypercar that proved hybrid systems belong at a racetrack. Electric motors fill "
        "every gap in the V8's power band, creating torque that defies physics. One third of "
        "the legendary Holy Trinity.",
    'huracán performante':
        "When it broke the record in 2017 the world was shocked. Active aerodynamics and a "
        "naturally aspirated V10 made it the unexpected benchmark. Clever engineering defeats "
        "brute force — the Performante proved it.",
    'gt3 rs':
        "Aerodynamics from Le Mans, an engine from the gods. The GT3 RS generates extraordinary "
        "downforce for a road-legal car. Its naturally aspirated flat-six proves that chassis "
        "dynamics and grip beat raw horsepower.",
    'mclaren p1':
        "McLaren's hybrid hypercar uses electric motors to fill every gap in the twin-turbo V8's "
        "power band. One of three cars that defined the hypercar era and reshaped what road "
        "cars could achieve.",
    '488 pista':
        "Pista means 'track' in Italian — this car earns the name. Ferrari shaved weight and "
        "transplanted learnings from the 488 GTE Le Mans racer. Side exhausts, forged wheels, "
        "and a scalpel-sharp chassis.",
    'radical sr8':
        "The outlier. Built more like a race car than a road car, the SR8 LM blurs the line "
        "between track-day machine and all-out racer. Remarkable power from a remarkably "
        "light and minimalist package.",
    '765lt':
        "LT stands for Longtail — McLaren's designation for their most focused track variants. "
        "The 765LT sheds weight ruthlessly and extracts every last tenth from a chassis that "
        "was already among the finest in the world.",
    '720s':
        "The 720S rewrote the supercar rulebook on arrival. Extreme aerodynamics, a carbon "
        "monocage tub, and a twin-turbo V8 that pulls ferociously from low rpm make it "
        "devastatingly fast on any track.",
    'gt3':
        "Porsche's long-running formula: naturally aspirated flat-six, rear-wheel drive, "
        "obsessive attention to chassis dynamics. The GT3 is the benchmark against which "
        "every performance car is measured.",
    'huracán evo':
        "The evolution of Lamborghini's V10 formula adds rear-wheel steering and updated "
        "aerodynamics to an already devastating platform. The naturally aspirated V10 remains "
        "one of the most aurally spectacular engines in production.",
    'zr1':
        "American muscle applied with genuine engineering precision. A supercharged V8 of "
        "extraordinary output, rear-wheel drive, and a chassis that surprised the European "
        "establishment with its capability.",
    'gt-r nismo':
        "Nissan's GT-R in its most extreme factory form. The twin-turbo V6 and all-wheel "
        "drive system form one of the most sophisticated performance platforms ever developed "
        "by a volume manufacturer.",
    '812 superfast':
        "A 800hp front-engined naturally aspirated V12 that somehow handles. Ferrari's most "
        "powerful GT car at the time of release, the 812 combines grand tourer refinement "
        "with genuinely ferocious performance.",
    '458 speciale':
        "The lightest, most powerful, most track-focused version of the 458. Ferrari stripped "
        "weight, sharpened responses, and elevated the naturally aspirated V8 to its absolute "
        "peak before the turbo era arrived.",
    'f8 tributo':
        "A tribute to Ferrari's greatest V8 engines. The F8 Tributo extracts 710hp from a "
        "3.9L twin-turbo and packages it in a lightweight mid-engine body refined in the "
        "F1 wind tunnel.",
    'aventador lp750':
        "The Superveloce — lightweight, more powerful, more focused than the standard Aventador. "
        "It strips weight aggressively and pushes the naturally aspirated V12 formula to its "
        "logical conclusion.",
    'corvette zr1':
        "The definitive American performance car of its generation. The ZR1's supercharged "
        "V8 and aggressive aerodynamics package proved that Chevrolet could compete with "
        "the world's best at the Nordschleife.",
}

# ── COLOR MAP ─────────────────────────────────────────────────────────────────
MFR_COLORS = {
    'Porsche': '#ff3c00', 'Mercedes': '#aabbcc', 'Lamborghini': '#ff8800',
    'Ferrari': '#e74c3c', 'McLaren': '#ff6b35', 'BMW': '#1e72c8',
    'Audi': '#b0b0b0', 'Nissan': '#cc2222', 'Koenigsegg': '#00ccff',
    'Pagani': '#d4af37', 'Bugatti': '#003189', 'Chevrolet': '#ffcc00',
    'Ford': '#003475', 'Lotus': '#00aa44', 'Radical': '#22aaff',
    'Other': '#888888',
}
RANK1_COLOR = '#00d4ff'

# ── HELPERS ───────────────────────────────────────────────────────────────────
def clean(name):
    return re.sub(r'\[.*?\]|\(.*?\)', '', str(name)).strip().lower()

def format_time(t):
    return re.sub(r'\[.*?\]|\(.*?\)', '', str(t)).strip() if not pd.isna(t) else 'N/A'

def get_description(name):
    cn = clean(name)
    for key, desc in DESCRIPTIONS.items():
        if key in cn:
            return desc
    return ("A serious contender earning its place among the fastest production cars "
            "ever recorded at the Nürburgring Nordschleife.")

def get_color(mfr, rank):
    return RANK1_COLOR if rank == 1 else MFR_COLORS.get(str(mfr), '#888888')

def safe_int(v):
    try: return int(float(v))
    except: return None

def merge_specs(row):
    """Pull manual specs for a car, trying progressively looser matches."""
    cn = clean(row.get('vehicle_clean', row.get('vehicle', '')))
    best = {}
    best_score = 0
    for key, specs in SPECS.items():
        kn = clean(key)
        if cn == kn:
            return specs                          # exact match — stop immediately
        words_cn, words_kn = set(cn.split()), set(kn.split())
        if words_cn and words_kn:
            overlap = len(words_cn & words_kn) / max(len(words_cn), len(words_kn))
            if overlap > best_score:
                best_score, best = overlap, specs
    return best if best_score >= 0.55 else {}

# ── LOAD SCRAPED DATA ─────────────────────────────────────────────────────────
print("=" * 55)
print("  Nürburgring Showcase Generator")
print("=" * 55)

df = None
for path in ['output/nurburgring_complete_data.csv', 'output/nurburgring_cleaned.csv']:
    if os.path.exists(path):
        df = pd.read_csv(path)
        print(f"✅ Loaded: {path} ({len(df)} cars)")
        break

if df is None:
    print("❌ No scraped CSV found. Run main.py first, then try again.")
    exit(1)

# Ensure required columns
def time_to_sec(t):
    if pd.isna(t): return None
    s = re.sub(r'\[.*?\]|\(.*?\)', '', str(t)).strip()
    try:
        if ':' in s:
            m, rest = s.split(':', 1)
            return int(m) * 60 + float(re.search(r'(\d+\.?\d*)', rest).group(1))
    except: pass

if 'lap_time_sec' not in df.columns:
    df['lap_time_sec'] = df['time'].apply(time_to_sec)

if 'vehicle_clean' not in df.columns:
    df['vehicle_clean'] = df['vehicle'].astype(str).apply(lambda x: re.sub(r'\[.*?\]', '', x).strip())

if 'manufacturer' not in df.columns:
    def get_mfr(n):
        for m in MFR_COLORS:
            if m.lower() in str(n).lower(): return m
        return 'Other'
    df['manufacturer'] = df['vehicle_clean'].apply(get_mfr)

df = df.dropna(subset=['lap_time_sec']).drop_duplicates(subset='vehicle')

# ── MERGE MANUAL SPECS ────────────────────────────────────────────────────────
print("🔧 Merging manual specs...")
for idx, row in df.iterrows():
    specs = merge_specs(row)
    if not specs:
        continue
    for col, val in specs.items():
        if col not in df.columns:
            df[col] = None
        if pd.isna(df.at[idx, col]) if col in df.columns else True:
            df.at[idx, col] = val

for col in ['hp', 'weight_kg']:
    if col not in df.columns:
        df[col] = None
df['hp']        = pd.to_numeric(df['hp'], errors='coerce')
df['weight_kg'] = pd.to_numeric(df['weight_kg'], errors='coerce')

# ── TOP 10 ────────────────────────────────────────────────────────────────────
top10 = df.nsmallest(10, 'lap_time_sec').reset_index(drop=True)

print("\n🏆 Your Top 10:")
for i, row in top10.iterrows():
    print(f"   {i+1:2d}. {row['vehicle_clean']:<45} {format_time(row.get('time',''))}")

# ── BUILD JS DATA ─────────────────────────────────────────────────────────────
cars_js = []
for i, row in top10.iterrows():
    rank  = i + 1
    mfr   = str(row.get('manufacturer', 'Other'))
    hp    = safe_int(row.get('hp'))
    wt    = safe_int(row.get('weight_kg'))
    ptw   = round(hp / wt * 1000) if hp and wt else None
    dt    = str(row['drivetrain']) if 'drivetrain' in row and pd.notna(row.get('drivetrain')) else '—'
    ec    = str(row['engine_config']) if 'engine_config' in row and pd.notna(row.get('engine_config')) else ''
    el    = str(row['engine_layout']) if 'engine_layout' in row and pd.notna(row.get('engine_layout')) else ''
    yr    = safe_int(row.get('year')) if pd.notna(row.get('year', None)) else None

    cars_js.append({
        'rank':       rank,
        'name':       row['vehicle_clean'],
        'time':       format_time(row.get('time', '')),
        'hp':         hp or '—',
        'weight':     wt or '—',
        'ptw':        ptw or '—',
        'drivetrain': dt,
        'engine':     ' '.join(filter(None, [el, ec])) or '—',
        'year':       str(yr) if yr else '—',
        'color':      get_color(mfr, rank),
        'desc':       get_description(row['vehicle_clean']),
    })

total     = len(df)
fastest   = format_time(top10.iloc[0].get('time', ''))
yr_min    = int(df['year'].min()) if df['year'].notna().any() else '—'
yr_max    = int(df['year'].max()) if df['year'].notna().any() else '—'

# ── HTML ──────────────────────────────────────────────────────────────────────
HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nürburgring — Top 10</title>
<link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Rajdhani:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<style>
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
:root{{--bg:#03040d;--s:rgba(255,255,255,.03);--b:rgba(255,255,255,.07);--t:#f0f0f0;--m:rgba(240,240,240,.42);--d:rgba(255,255,255,.06)}}
body{{background:var(--bg);color:var(--t);font-family:'Rajdhani',sans-serif;overflow-x:hidden}}
#cv{{position:fixed;inset:0;z-index:0;pointer-events:none}}
#app{{position:relative;z-index:1;padding:0 32px 100px}}
header{{padding:80px 0 56px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:14px;max-width:900px;margin:0 auto}}
.ey{{font-size:11px;font-weight:700;letter-spacing:5px;text-transform:uppercase;color:var(--m);display:flex;align-items:center;gap:12px}}
.ey::before,.ey::after{{content:'';width:40px;height:1px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.25))}}
.ey::after{{background:linear-gradient(90deg,rgba(255,255,255,.25),transparent)}}
h1{{font-family:'Bebas Neue',sans-serif;font-size:clamp(56px,10vw,120px);line-height:.88;letter-spacing:3px;background:linear-gradient(160deg,#fff 40%,rgba(255,255,255,.3));-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text}}
.sub{{font-size:15px;line-height:1.7;color:var(--m);max-width:480px}}
.hl{{width:80px;height:1px;margin:4px auto 0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.3),transparent)}}
.sl{{max-width:1440px;margin:0 auto 28px;font-size:11px;font-weight:700;letter-spacing:4px;text-transform:uppercase;color:var(--m);display:flex;align-items:center;gap:16px}}
.sl::after{{content:'';flex:1;height:1px;background:var(--b)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:18px;max-width:1440px;margin:0 auto}}
.card{{position:relative;background:var(--s);border:1px solid var(--b);border-radius:14px;padding:30px 26px 26px;min-height:340px;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden;transition:transform .35s cubic-bezier(.2,.8,.2,1),border-color .35s,box-shadow .35s,background .35s;animation:fu .6s ease both}}
.card::after{{content:'';position:absolute;inset:0;border-radius:14px;background:radial-gradient(ellipse at 20% 0%,var(--ac,transparent),transparent 65%);opacity:0;transition:opacity .4s;pointer-events:none}}
.card:hover{{transform:translateY(-8px) scale(1.01);border-color:var(--ac);box-shadow:0 24px 64px rgba(0,0,0,.55),0 0 40px var(--gw,transparent);background:rgba(255,255,255,.055)}}
.card:hover::after{{opacity:.08}}
.rb{{position:absolute;right:14px;top:6px;font-family:'Bebas Neue',sans-serif;font-size:110px;line-height:.88;color:var(--d);user-select:none;transition:color .35s,transform .35s}}
.card:hover .rb{{color:var(--rg,rgba(255,255,255,.07));transform:scale(1.05)}}
.ct{{position:relative;z-index:1}}
.cl{{font-size:11px;font-weight:700;letter-spacing:4px;text-transform:uppercase;color:var(--m);margin-bottom:8px}}
.cn{{font-family:'Bebas Neue',sans-serif;font-size:26px;letter-spacing:1px;line-height:1.05}}
.cm{{font-size:12px;color:var(--m);margin-top:4px}}
.bar{{height:2px;border-radius:2px;background:var(--ac);width:36px;margin:20px 0;transition:width .55s cubic-bezier(.2,.8,.2,1)}}
.card:hover .bar{{width:100%}}
.lt{{font-family:'Bebas Neue',sans-serif;font-size:48px;letter-spacing:3px;line-height:1;color:var(--ac)}}
.ll{{font-size:10px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:var(--m);margin-top:3px}}
.stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:22px;opacity:0;transform:translateY(10px);transition:opacity .3s ease .08s,transform .3s ease .08s}}
.card:hover .stats{{opacity:1;transform:translateY(0)}}
.sv{{font-family:'Bebas Neue',sans-serif;font-size:24px;letter-spacing:1px;line-height:1}}
.sk{{font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:var(--m);margin-top:2px}}
.desc{{font-size:13px;line-height:1.65;color:var(--m);margin-top:16px;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden;opacity:0;transform:translateY(8px);transition:opacity .3s ease .13s,transform .3s ease .13s}}
.card:hover .desc{{opacity:1;transform:translateY(0)}}
.pill{{display:inline-block;margin-top:12px;padding:4px 10px;border:1px solid var(--ac);border-radius:5px;font-size:10px;font-weight:700;letter-spacing:2.5px;text-transform:uppercase;color:var(--ac);opacity:0;transition:opacity .3s ease .18s}}
.card:hover .pill{{opacity:1}}
.footer{{max-width:1440px;margin:64px auto 0;display:flex;justify-content:center;flex-wrap:wrap}}
.fs{{padding:24px 48px;text-align:center;border-right:1px solid var(--b)}}
.fs:last-child{{border:none}}
.fv{{font-family:'Bebas Neue',sans-serif;font-size:40px;letter-spacing:2px;color:rgba(255,255,255,.85)}}
.fk{{font-size:11px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:var(--m);margin-top:4px}}
@keyframes fu{{from{{opacity:0;transform:translateY(28px)}}to{{opacity:1;transform:translateY(0)}}}}
::-webkit-scrollbar{{width:5px}}::-webkit-scrollbar-thumb{{background:rgba(255,255,255,.1);border-radius:3px}}
</style>
</head>
<body>
<canvas id="cv"></canvas>
<div id="app">
  <header>
    <div class="ey">Nürburgring Nordschleife &mdash; Production Cars</div>
    <h1>TOP 10<br>LAP TIMES</h1>
    <p class="sub">20.8 km of asphalt, 154 corners, zero margin for error. Dataset: {total} cars scraped from Wikipedia.</p>
    <div class="hl"></div>
  </header>
  <div class="sl">Ranked by fastest recorded production lap</div>
  <div class="grid" id="grid"></div>
  <div class="footer">
    <div class="fs"><div class="fv">{total}</div><div class="fk">Cars in Dataset</div></div>
    <div class="fs"><div class="fv">20.8<small style="font-size:20px">km</small></div><div class="fk">Track Length</div></div>
    <div class="fs"><div class="fv">154</div><div class="fk">Corners</div></div>
    <div class="fs"><div class="fv">{fastest}</div><div class="fk">Current Record</div></div>
    <div class="fs"><div class="fv">{yr_min}&ndash;{yr_max}</div><div class="fk">Years Covered</div></div>
  </div>
</div>
<script>
const DATA={json.dumps(cars_js)};
const grid=document.getElementById('grid');
DATA.forEach((c,i)=>{{
  const[r,g,b]=[1,3,5].map(o=>parseInt(c.color.slice(o,o+2),16));
  const gw=`rgba(${{r}},${{g}},${{b}},.22)`,rg=`rgba(${{r}},${{g}},${{b}},.12)`;
  const el=document.createElement('div');
  el.className='card';
  el.style.cssText=`--ac:${{c.color}};--gw:${{gw}};--rg:${{rg}};animation-delay:${{i*.065}}s`;
  el.innerHTML=`<div class="rb">${{String(c.rank).padStart(2,'0')}}</div>
  <div class="ct"><div class="cl">Rank #${{c.rank}}</div><div class="cn">${{c.name}}</div><div class="cm">${{c.year}} &middot; ${{c.engine}}</div></div>
  <div><div class="bar"></div><div class="lt">${{c.time}}</div><div class="ll">Lap Time &mdash; mm:ss.ms</div>
  <div class="stats">
    <div><div class="sv">${{c.hp}}</div><div class="sk">HP</div></div>
    <div><div class="sv">${{c.weight}}</div><div class="sk">kg</div></div>
    <div><div class="sv">${{c.ptw}}</div><div class="sk">HP/T</div></div>
  </div>
  <div class="desc">${{c.desc}}</div><div class="pill">${{c.drivetrain}}</div></div>`;
  grid.appendChild(el);
}});
// Three.js background
const cv=document.getElementById('cv');
const rr=new THREE.WebGLRenderer({{canvas:cv,alpha:true,antialias:true}});
rr.setPixelRatio(Math.min(devicePixelRatio,2));rr.setSize(innerWidth,innerHeight);
const sc=new THREE.Scene(),cm=new THREE.PerspectiveCamera(65,innerWidth/innerHeight,.1,2000);
cm.position.set(0,10,60);
const pp=new Float32Array(1200*3);
for(let i=0;i<1200;i++){{pp[i*3]=(Math.random()-.5)*500;pp[i*3+1]=(Math.random()-.5)*400;pp[i*3+2]=(Math.random()-.5)*400;}}
const pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.BufferAttribute(pp,3));
sc.add(new THREE.Points(pg,new THREE.PointsMaterial({{color:0x3366aa,size:.55,transparent:true,opacity:.45,sizeAttenuation:true}})));
const gh=new THREE.GridHelper(600,60,0x0a0e1a,0x0a0e1a);gh.material.transparent=true;gh.material.opacity=.5;gh.position.y=-40;sc.add(gh);
function ring(rad,tube,col,rx,ry){{const m=new THREE.Mesh(new THREE.TorusGeometry(rad,tube,8,100),new THREE.MeshBasicMaterial({{color:col,wireframe:true,transparent:true,opacity:.3}}));m.rotation.x=rx;m.rotation.y=ry;sc.add(m);return m;}}
const r1=ring(90,1.2,0x0d2040,Math.PI/2.8,0),r2=ring(140,.7,0x081828,-Math.PI/3.5,Math.PI/5),r3=ring(55,.5,0x0a3060,Math.PI/4,0);
let t=0;(function a(){{requestAnimationFrame(a);t+=.004;
r1.rotation.z+=.0012;r2.rotation.z-=.0008;r2.rotation.x+=.0003;r3.rotation.y+=.0015;r3.rotation.z+=.001;
cm.position.x=Math.sin(t*.25)*8;cm.position.y=10+Math.cos(t*.18)*5;cm.lookAt(0,0,0);
rr.render(sc,cm);}})();
window.addEventListener('resize',()=>{{cm.aspect=innerWidth/innerHeight;cm.updateProjectionMatrix();rr.setSize(innerWidth,innerHeight);}});
</script>
</body>
</html>"""

# ── WRITE & OPEN ──────────────────────────────────────────────────────────────
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    f.write(HTML)

print(f"\n✅ Saved → {OUTPUT_FILE}")
print("🚀 Opening in browser...")

webbrowser.open('file://' + os.path.abspath(OUTPUT_FILE))