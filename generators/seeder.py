def generate_seeder(model: str, count: int = 10) -> str:
    return f"""<?php

namespace Database\\Seeders;

use App\\Models\\{model};
use Illuminate\\Database\\Seeder;

class {model}Seeder extends Seeder
{{
    public function run(): void
    {{
        {model}::factory({count})->create();
    }}
}}
"""