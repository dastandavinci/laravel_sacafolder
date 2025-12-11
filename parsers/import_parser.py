import json
import csv
from pathlib import Path

def import_from_file(filepath: Path) -> dict:
    print(f"Importing fields from {filepath}...")
    try:
        if filepath.suffix == ".json":
            data = json.load(filepath.open(encoding="utf-8"))
            fields = {}
            for field_def in data.get("fields", []):
                name = field_def.get("name")
                ftype = field_def.get("type", "string")
                mods = field_def.get("modifiers", [])
                if name:
                    fields[name] = (ftype, mods)
            print(f"✓ Imported {len(fields)} fields")
            return fields
        elif filepath.suffix == ".csv":
            fields = {}
            with filepath.open(encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    name = row.get("name", "").strip()
                    ftype = row.get("type", "string").strip()
                    mods_str = row.get("modifiers", "").strip()
                    mods = [m.strip() for m in mods_str.split(",") if m.strip()]
                    if name:
                        fields[name] = (ftype, mods)
            print(f"✓ Imported {len(fields)} fields")
            return fields
        else:
            print("Unsupported format. Use .json or .csv")
            return {}
    except Exception as e:
        print(f"Error importing: {e}")
        return {}