"""
Generate manual_specs.csv file
Run this to create the file with all 80 cars
"""

import pandas as pd

# Your 80 cars with complete specs
data = {
    'vehicle_clean': [
        'Mercedes-AMG One', 'Porsche 911 GT2 RS (991.2)', 'Manthey Porsche 911 GT3 RS',
        'Lamborghini Aventador SVJ', 'Porsche 911 GT2 RS MR', 'Mercedes-AMG GT Black Series',
        'Porsche 918 Spyder', 'Lamborghini Huracán Performante', 'Porsche 911 GT3 RS (992)',
        'Radical SR8 LM', 'Ferrari 488 Pista', 'McLaren P1', 'Lamborghini Huracán Evo',
        'Porsche 911 GT3 (992)', 'Nissan GT-R Nismo', 'McLaren 720S', 'Porsche 911 GT3 (991.2)',
        'Ferrari 458 Italia', 'Chevrolet Corvette ZR1 (C7)', 'Porsche 911 Turbo S (992)',
        'Lamborghini Aventador LP750-4 SV', 'Mercedes-AMG GT R Pro', 'Porsche 911 GT3 (997.2)',
        'Ferrari 812 Superfast', 'McLaren 765LT', 'Porsche 911 GT2 (997.2)', 'BMW M4 CSL',
        'Lamborghini Gallardo LP570-4 Superleggera', 'Chevrolet Corvette Z06 (C7)',
        'Porsche 911 Turbo S (991.2)', 'Ferrari F8 Tributo', 'McLaren 600LT',
        'Porsche Cayman GT4 RS', 'Lamborghini Huracán STO', 'Ferrari 488 GTB',
        'Porsche 911 Turbo (992)', 'McLaren 570S', 'BMW M2 CS', 'Audi R8 V10 Plus',
        'Nissan GT-R (R35)', 'Porsche 718 Cayman GT4', 'Ferrari 458 Speciale',
        'Mercedes-AMG GT R', 'Lamborghini Gallardo LP560-4', 'Porsche 911 Carrera S (992)',
        'McLaren 540C', 'BMW M4 CS (G82)', 'Audi RS3 (Typ 8Y)', 'Porsche 911 GT3 (996)',
        'Ford Mustang Shelby GT500', 'Lamborghini Aventador LP700-4', 'Porsche 911 GT3 RS (997)',
        'Ferrari 430 Scuderia', 'McLaren 650S', 'Lamborghini Gallardo LP550-2 Valentino Balboni',
        'Porsche 911 Turbo (997.2)', 'Mercedes-AMG GT S', 'BMW M5 CS', 'Audi R8 V10',
        'Ferrari California T', 'Porsche Panamera Turbo S', 'Lamborghini Murciélago LP670-4 SV',
        'McLaren MP4-12C', 'Nissan GT-R (R35) Track Edition', 'Chevrolet Corvette C7 Z51',
        'Porsche 911 Carrera GTS (991)', 'Ferrari 360 Challenge Stradale', 'Mercedes-AMG C63 S Coupe',
        'BMW M3 CS (F80)', 'Lamborghini Gallardo LP520', 'Porsche Boxster Spyder (981)',
        'Audi RS6 Avant (C7)', 'McLaren 12C Spider', 'Ferrari F12berlinetta', 'Porsche Cayman GT4',
        'Lamborghini Huracán LP580-2', 'BMW M2 Competition', 'Mercedes-AMG A45 S',
        'Nissan 370Z Nismo', 'Porsche 911 Carrera (991)'
    ],
    'hp': [
        1063, 700, 520, 770, 700, 720, 887, 640, 525, 360, 710, 903, 640, 510, 600,
        710, 500, 570, 755, 650, 750, 585, 450, 800, 765, 530, 543, 570, 650, 580,
        710, 600, 500, 640, 670, 580, 570, 450, 610, 565, 420, 605, 585, 560, 450,
        540, 550, 400, 381, 760, 700, 450, 510, 641, 550, 500, 522, 635, 540, 560,
        630, 670, 616, 565, 460, 450, 425, 510, 460, 520, 375, 560, 616, 740, 385,
        580, 410, 421, 350, 370
    ],
    'weight_kg': [
        1695, 1470, 1430, 1525, 1470, 1520, 1674, 1382, 1450, 650, 1280, 1490, 1422,
        1418, 1740, 1283, 1430, 1380, 1635, 1640, 1525, 1555, 1395, 1630, 1339, 1440,
        1625, 1340, 1598, 1595, 1330, 1247, 1415, 1339, 1370, 1640, 1313, 1550, 1555,
        1740, 1420, 1290, 1555, 1410, 1515, 1311, 1730, 1570, 1350, 1995, 1575, 1375,
        1250, 1330, 1380, 1570, 1645, 1900, 1595, 1729, 2050, 1565, 1336, 1752, 1530,
        1445, 1180, 1730, 1585, 1430, 1315, 1995, 1474, 1630, 1340, 1389, 1550, 1550,
        1496, 1380
    ],
    'drivetrain': [
        'AWD', 'RWD', 'RWD', 'AWD', 'RWD', 'RWD', 'AWD', 'AWD', 'RWD', 'RWD', 'RWD',
        'RWD', 'AWD', 'RWD', 'AWD', 'RWD', 'RWD', 'RWD', 'RWD', 'AWD', 'AWD', 'RWD',
        'RWD', 'RWD', 'RWD', 'RWD', 'RWD', 'AWD', 'RWD', 'AWD', 'RWD', 'RWD', 'RWD',
        'RWD', 'RWD', 'AWD', 'RWD', 'RWD', 'AWD', 'AWD', 'RWD', 'RWD', 'RWD', 'AWD',
        'RWD', 'RWD', 'RWD', 'AWD', 'RWD', 'RWD', 'AWD', 'RWD', 'RWD', 'RWD', 'RWD',
        'AWD', 'RWD', 'AWD', 'AWD', 'RWD', 'AWD', 'AWD', 'RWD', 'AWD', 'RWD', 'RWD',
        'RWD', 'RWD', 'RWD', 'AWD', 'RWD', 'AWD', 'RWD', 'RWD', 'RWD', 'RWD', 'RWD',
        'AWD', 'RWD', 'RWD'
    ],
    'engine_layout': [
        'Mid', 'Rear', 'Rear', 'Mid', 'Rear', 'Front', 'Mid', 'Mid', 'Rear', 'Mid',
        'Mid', 'Mid', 'Mid', 'Rear', 'Front', 'Mid', 'Rear', 'Mid', 'Front', 'Rear',
        'Mid', 'Front', 'Rear', 'Front', 'Mid', 'Rear', 'Front', 'Mid', 'Front', 'Rear',
        'Mid', 'Mid', 'Mid', 'Mid', 'Mid', 'Rear', 'Mid', 'Front', 'Mid', 'Front',
        'Mid', 'Mid', 'Front', 'Mid', 'Rear', 'Mid', 'Front', 'Front', 'Rear', 'Front',
        'Mid', 'Rear', 'Mid', 'Mid', 'Mid', 'Rear', 'Front', 'Front', 'Mid', 'Front',
        'Front', 'Mid', 'Mid', 'Front', 'Front', 'Rear', 'Mid', 'Front', 'Front', 'Mid',
        'Mid', 'Front', 'Mid', 'Front', 'Mid', 'Mid', 'Front', 'Front', 'Front', 'Rear'
    ],
    'engine_config': [
        'V6', 'Flat-6', 'Flat-6', 'V12', 'Flat-6', 'V8', 'V8', 'V10', 'Flat-6', 'V8',
        'V8', 'V8', 'V10', 'Flat-6', 'V6', 'V8', 'Flat-6', 'V8', 'V8', 'Flat-6', 'V12',
        'V8', 'Flat-6', 'V12', 'V8', 'Flat-6', 'I6', 'V10', 'V8', 'Flat-6', 'V8', 'V8',
        'Flat-6', 'V10', 'V8', 'Flat-6', 'V8', 'I6', 'V10', 'V6', 'Flat-6', 'V8', 'V8',
        'V10', 'Flat-6', 'V8', 'I6', 'I5', 'Flat-6', 'V8', 'V12', 'Flat-6', 'V8', 'V8',
        'V10', 'Flat-6', 'V8', 'V8', 'V10', 'V8', 'V8', 'V12', 'V8', 'V6', 'V8', 'Flat-6',
        'V8', 'V8', 'I6', 'V10', 'Flat-6', 'V8', 'V8', 'V12', 'Flat-6', 'V10', 'I6', 'I4',
        'V6', 'Flat-6'
    ]
}

# Create DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv('manual_specs.csv', index=False)

print("="*70)
print("✅ SUCCESS!")
print("="*70)
print(f"\nCreated manual_specs.csv with {len(df)} cars!")
print(f"\nFile location: manual_specs.csv")
print(f"\nColumns: {', '.join(df.columns)}")
print(f"\n📋 Sample (first 5 cars):")
print(df.head().to_string())
print(f"\n{'='*70}")
print("✅ File created successfully!")
print("="*70)
print("\n🎉 Now run: python merge_manual_specs.py")