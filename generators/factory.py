def generate_factory(model: str, fields: dict) -> str:
    lines = []
    for name, (ftype, mods) in fields.items():
        if name in {"id", "created_at", "updated_at", "deleted_at"}:
            continue
        if name.endswith("_id"):
            rel = "".join(p.capitalize() for p in name[:-3].split("_"))
            lines.append(f"            '{name}' => \\App\\Models\\{rel}::factory(),")
            continue
        if "email" in name.lower():
            lines.append(f"            '{name}' => $this->faker->unique()->safeEmail(),")
        elif name in {"name", "title", "username", "full_name", "first_name"}:
            lines.append(f"            '{name}' => $this->faker->name(),")
        elif name == "last_name":
            lines.append(f"            '{name}' => $this->faker->lastName(),")
        elif "phone" in name:
            lines.append(f"            '{name}' => $this->faker->phoneNumber(),")
        elif ftype in {"text", "longtext"}:
            lines.append(f"            '{name}' => $this->faker->paragraph(),")
        elif ftype in {"integer", "bigint"}:
            lines.append(f"            '{name}' => $this->faker->numberBetween(1, 1000),")
        elif ftype == "boolean":
            lines.append(f"            '{name}' => $this->faker->boolean(),")
        elif ftype in {"decimal", "float", "double"}:
            lines.append(f"            '{name}' => $this->faker->randomFloat(2, 0, 1000),")
        elif ftype == "date":
            lines.append(f"            '{name}' => $this->faker->date(),")
        elif ftype in {"datetime", "timestamp"}:
            lines.append(f"            '{name}' => $this->faker->dateTime(),")
        elif ftype == "uuid":
            lines.append(f"            '{name}' => $this->faker->uuid(),")
        elif ftype == "enum":
            enum_values = [m for m in mods if m not in {"nullable", "unique", "index"}]
            if enum_values:
                vals = ", ".join(f"'{v}'" for v in enum_values)
                lines.append(f"            '{name}' => $this->faker->randomElement([{vals}]),")
        else:
            lines.append(f"            '{name}' => $this->faker->word(),")

    body = "\n".join(lines) if lines else "            // TODO: add fields"
    return f"""<?php

namespace Database\\Factories;

use App\\Models\\{model};
use Illuminate\\Database\\Eloquent\\Factories\\Factory;

class {model}Factory extends Factory
{{
    protected $model = {model}::class;

    public function definition(): array
    {{
        return [
{body}
        ];
    }}
}}
"""