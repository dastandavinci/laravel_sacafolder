def generate_relationship_methods(fields: dict) -> list[str]:
    methods = []
    for name, (ftype, mods) in fields.items():
        if name.endswith("_id"):
            base = name[:-3]
            model = "".join(part.capitalize() for part in base.split("_"))
            method_name = base
            methods.append(f"""
    public function {method_name}()
    {{
        return $this->belongsTo({model}::class);
    }}""")
    return methods


def generate_model(model: str, table: str, fillable: list[str], soft: bool, fields: dict) -> str:
    soft_import = "use Illuminate\\Database\\Eloquent\\SoftDeletes;\n" if soft else ""
    soft_trait = "\n    use SoftDeletes;" if soft else ""
    fill_str = ",\n        ".join(f"'{f}'" for f in fillable) if fillable else ""

    relationships = generate_relationship_methods(fields)
    rel_code = "\n".join(relationships) if relationships else ""

    casts = []
    for name, (ftype, _) in fields.items():
        if ftype == "boolean":
            casts.append(f"'{name}' => 'boolean'")
        elif ftype == "json":
            casts.append(f"'{name}' => 'array'")
        elif ftype in {"datetime", "timestamp"}:
            casts.append(f"'{name}' => 'datetime'")
        elif ftype == "date":
            casts.append(f"'{name}' => 'date'")
    casts_code = ""
    if casts:
        casts_str = ",\n        ".join(casts)
        casts_code = f"""

    protected $casts = [
        {casts_str}
    ];"""

    return f"""<?php

namespace App\\Models;

use Illuminate\\Database\\Eloquent\\Factories\\HasFactory;
use Illuminate\\Database\\Eloquent\\Model;
{soft_import}
class {model} extends Model
{{
    use HasFactory;{soft_trait}

    protected $table = '{table}';

    protected $fillable = [
        {fill_str}
    ];{casts_code}{rel_code}
}}
"""