import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.pluralizer import pluralize

def generate_migration(table: str, fields: dict, soft_deletes: bool) -> str:
    lines = ["            $table->id();"]
    for field, (ftype, mods) in fields.items():
        if field in {"id", "created_at", "updated_at", "deleted_at"}:
            continue

        if ftype == "foreign":
            ref_table = mods[0] if mods else "users"
            line = f"$table->foreignId('{field}')->constrained('{ref_table}')"
            if "cascade" in mods:
                line += "->cascadeOnDelete()"
            lines.append(f"            {line};")
            continue

        if ftype == "uuid":
            col = f"$table->uuid('{field}')"
        elif ftype == "ulid":
            col = f"$table->ulid('{field}')"
        elif ftype == "enum":
            enum_values = [m for m in mods if m not in {"nullable", "unique", "index"}]
            if enum_values:
                values = ", ".join(f"'{v}'" for v in enum_values)
                col = f"$table->enum('{field}', [{values}])"
            else:
                col = f"$table->string('{field}')"
        else:
            type_map = {
                "string": f"$table->string('{field}')",
                "text": f"$table->text('{field}')",
                "longtext": f"$table->longText('{field}')",
                "integer": f"$table->integer('{field}')",
                "bigint": f"$table->bigInteger('{field}')",
                "boolean": f"$table->boolean('{field}')",
                "date": f"$table->date('{field}')",
                "datetime": f"$table->dateTime('{field}')",
                "timestamp": f"$table->timestamp('{field}')",
                "json": f"$table->json('{field}')",
            }
            col = type_map.get(ftype, f"$table->string('{field}')")
            if ftype in {"decimal", "float", "double"}:
                prec = next((m for m in mods if "," in m), "8,2")
                col = f"$table->decimal('{field}', {prec})"

        if "nullable" in mods:
            col += "->nullable()"
        if "unique" in mods:
            col += "->unique()"
        if "index" in mods:
            col += "->index()"
        for m in mods:
            if m.startswith("default(") and m.endswith(")"):
                val = m[8:-1].strip()
                if val.lower() in {"null", "true", "false"} or val.replace(".", "", 1).replace("-", "", 1).isdigit():
                    col += f"->default({val})"
                else:
                    col += f"->default('{val}')"

        lines.append(f"            {col};")

    lines.append("            $table->timestamps();")
    if soft_deletes:
        lines.append("            $table->softDeletes();")

    body = "\n".join(lines)
    return f"""<?php

use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{{
    public function up(): void
    {{
        Schema::create('{table}', function (Blueprint $table) {{
{body}
        }});
    }}

    public function down(): void
    {{
        Schema::dropIfExists('{table}');
    }}
}};
"""