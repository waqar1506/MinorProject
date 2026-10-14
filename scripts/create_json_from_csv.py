import csv
import json
import os

data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')

# CSV to JSON conversion
csv_files = {
    'delhi_zones.csv': 'delhi_zones.json',
    'delhi_drainage.csv': 'delhi_drainage.json',
    'delhi_rainfall.csv': 'delhi_rainfall.json'
}

for csv_file, json_file in csv_files.items():
    csv_path = os.path.join(data_dir, csv_file)
    json_path = os.path.join(data_dir, json_file)
    
    if os.path.exists(csv_path):
        print(f"Converting {csv_file} to JSON...")
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            data = list(reader)
        
        # Convert numeric fields
        for row in data:
            for key in row:
                try:
                    if row[key].isdigit():
                        row[key] = int(row[key])
                    elif row[key].replace('.', '').isdigit():
                        row[key] = float(row[key])
                except:
                    pass
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        print(f"  -> {json_file} created")

print("Done!")
