import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.ui import ask_yes_no

def parse_field(line: str):
    parts = [p.strip() for p in line.split(":")]
    if not parts[0]:
        raise ValueError("Field name cannot be empty")
    name = parts[0]
    if not name.replace("_", "").isalnum():
        raise ValueError(f"Invalid field name: {name}")
    ftype = parts[1].lower() if len(parts) > 1 else "string"
    mods = []
    if len(parts) > 2:
        mod_str = ":".join(parts[2:])
        mods = [m.strip() for m in mod_str.split(",") if m.strip()]
    return name, ftype, mods


def get_fields_interactive() -> dict:
    fields = {}
    print("\nEnter fields (type 'done' when finished)")
    print("Format: field_name:type:modifiers")
    print("Examples: title:string:nullable, user_id:foreign:users,cascade")
    while True:
        line = input("  > ").strip()
        if line.lower() == "done":
            break
        if not line or ":" not in line:
            print("Invalid format. Use: name:type:modifiers")
            continue
        try:
            name, ftype, mods = parse_field(line)
            if name in fields:
                if not ask_yes_no(f"Field '{name}' exists. Overwrite?"):
                    continue
            fields[name] = (ftype, mods)
            print(f"  ✓ Added: {name} ({ftype})")
        except ValueError as e:
            print(f"Error: {e}")
    return fields