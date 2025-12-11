import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.pluralizer import singularize

def generate_test(model: str, table: str, fields: dict) -> str:
    singular = model.lower()
    test_field = None
    for name, _ in fields.items():
        if name not in {"id", "created_at", "updated_at", "deleted_at"}:
            test_field = name
            break

    test_assertion = f"'id' => ${singular}->id"
    if test_field:
        test_assertion += f",\n            '{test_field}' => ${singular}->{test_field}"

    return f"""<?php

namespace Tests\\Feature;

use App\\Models\\{model};
use Illuminate\\Foundation\\Testing\\RefreshDatabase;
use Tests\\TestCase;

class {model}Test extends TestCase
{{
    use RefreshDatabase;

    public function test_can_create_{singular}(): void
    {{
        ${singular} = {model}::factory()->create();
        $this->assertDatabaseHas('{table}', [
            {test_assertion}
        ]);
    }}

    public function test_can_update_{singular}(): void
    {{
        ${singular} = {model}::factory()->create();
        $this->assertTrue(true); // Placeholder – add real update test
    }}

    public function test_can_delete_{singular}(): void
    {{
        ${singular} = {model}::factory()->create();
        ${singular}->delete();
        $this->assertSoftDeleted('{table}', [
            'id' => ${singular}->id
        ]);
    }}
}}
"""