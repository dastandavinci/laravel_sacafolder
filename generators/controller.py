def _format_rules(rules_dict: dict) -> str:
    lines = []
    for field, rules in rules_dict.items():
        rules_str = "', '".join(rules)
        lines.append(f"            '{field}' => ['{rules_str}'],")
    return "\n".join(lines) if lines else "            // Add validation rules"


def generate_controller(model: str, table: str, validation_rules_store: dict, validation_rules_update: dict) -> str:
    singular = model.lower()
    validation_code_store = _format_rules(validation_rules_store)
    validation_code_update = _format_rules(validation_rules_update)

    return f"""<?php

namespace App\\Http\\Controllers;

use App\\Models\\{model};
use Illuminate\\Http\\Request;

class {model}Controller extends Controller
{{
    public function index()
    {{
        ${table} = {model}::all();
        return view('{table}.index', compact('{table}'));
    }}

    public function create()
    {{
        return view('{table}.create');
    }}

    public function store(Request $request)
    {{
        $validated = $request->validate([
{validation_code_store}
        ]);

        ${singular} = {model}::create($validated);
        return redirect()->route('{table}.index')->with('success', '{model} created successfully.');
    }}

    public function show({model} ${singular})
    {{
        return view('{table}.show', compact('{singular}'));
    }}

    public function edit({model} ${singular})
    {{
        return view('{table}.edit', compact('{singular}'));
    }}

    public function update(Request $request, {model} ${singular})
    {{
        $validated = $request->validate([
{validation_code_update}
        ]);

        ${singular}->update($validated);
        return redirect()->route('{table}.show', ${singular})->with('success', '{model} updated successfully.');
    }}

    public function destroy({model} ${singular})
    {{
        ${singular}->delete();
        return redirect()->route('{table}.index')->with('success', '{model} deleted successfully.');
    }}
}}
"""