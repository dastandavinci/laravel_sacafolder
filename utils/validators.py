from typing import Dict, List

def generate_validation_rules(fields: Dict[str, tuple], table: str, update: bool = False, model: str = "") -> Dict[str, List[str]]:
    rules = {}
    for name, (ftype, mods) in fields.items():
        if name in {"id", "created_at", "updated_at", "deleted_at"}:
            continue
        field_rules = []
        if "nullable" not in mods:
            field_rules.append("required")
        else:
            field_rules.append("nullable")

        type_rules = {
            "string": ["string", "max:255"],
            "text": ["string"],
            "integer": ["integer"],
            "bigint": ["integer"],
            "boolean": ["boolean"],
            "date": ["date"],
            "datetime": ["date"],
            "email": ["email"],
            "json": ["json"],
            "uuid": ["uuid"],
        }
        if ftype in type_rules:
            field_rules.extend(type_rules[ftype])
        elif ftype == "foreign":
            ref_table = mods[0] if mods else "users"
            field_rules.extend(["integer", f"exists:{ref_table},id"])

        if "unique" in mods:
            if update:
                field_rules.append(f"unique:{table},{name},${{{model.lower()}->id}}")
            else:
                field_rules.append(f"unique:{table},{name}")

        if "email" in name.lower():
            field_rules.append("email")

        rules[name] = field_rules
    return rules