#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from config import PROJECT_ROOT, MIGRATION_TIMESTAMP
from utils.ui import ask_yes_no, print_header
from parsers.field_parser import get_fields_interactive
from parsers.import_parser import import_from_file
from generators.migration import generate_migration
from generators.model import generate_model
from generators.controller import generate_controller
from generators.factory import generate_factory
from generators.seeder import generate_seeder
from generators.test import generate_test
from generators.views import generate_index_view, generate_create_view
from utils.validators import generate_validation_rules
from utils.pluralizer import pluralize


def main():
    print_header()

    parser = argparse.ArgumentParser(description="Laravel Full CRUD Scaffold Generator")
    parser.add_argument("--import", type=Path, dest="import_file", help="Import fields from JSON/CSV")
    args = parser.parse_args()

    model = input("Model name (e.g. Post): ").strip()
    if not model:
        print("No model name provided. Exiting.")
        return

    table = pluralize(model.lower())
    table_input = input(f"Table name [default: {table}]: ").strip()
    table = table_input or table

    soft_deletes = ask_yes_no("Add soft deletes?")

    # Get fields
    if args.import_file:
        fields = import_from_file(args.import_file)
    else:
        fields = get_fields_interactive()

    if not fields:
        print("No fields defined. Exiting.")
        return

    # Validation rules
    val_store = generate_validation_rules(fields, table, update=False, model=model)
    val_update = generate_validation_rules(fields, table, update=True, model=model)

    fillable = [f for f in fields if f not in {"id", "created_at", "updated_at", "deleted_at"}]

    # Generate code
    migration = generate_migration(table, fields, soft_deletes)
    model_code = generate_model(model, table, fillable, soft_deletes, fields)
    controller_code = generate_controller(model, table, val_store, val_update)
    factory_code = generate_factory(model, fields)
    seeder_code = generate_seeder(model)
    test_code = generate_test(model, table, fields)
    index_view = generate_index_view(model, table, fields)
    create_view = generate_create_view(model, table, fields)

    # File list
    ts = MIGRATION_TIMESTAMP()
    files = [
        (PROJECT_ROOT / "database/migrations" / f"{ts}_create_{table}_table.php", migration, "Migration"),
        (PROJECT_ROOT / "app/Models" / f"{model}.php", model_code, "Model"),
        (PROJECT_ROOT / "app/Http/Controllers" / f"{model}Controller.php", controller_code, "Controller"),
        (PROJECT_ROOT / "database/factories" / f"{model}Factory.php", factory_code, "Factory"),
        (PROJECT_ROOT / "database/seeders" / f"{model}Seeder.php", seeder_code, "Seeder"),
        (PROJECT_ROOT / "tests/Feature" / f"{model}Test.php", test_code, "Test"),
        (PROJECT_ROOT / "resources/views" / table / "index.blade.php", index_view, "Index View"),
        (PROJECT_ROOT / "resources/views" / table / "create.blade.php", create_view, "Create View"),
    ]

    print("\nFiles to generate:")
    for path, _, label in files:
        print(f"  • {path.relative_to(PROJECT_ROOT)} ({label})")

    if not ask_yes_no("\nCreate these files?"):
        print("Cancelled.")
        return

    created = []
    for path, content, label in files:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() and not ask_yes_no(f"Overwrite {path.name}?"):
            continue
        path.write_text(content, encoding="utf-8")
        created.append(path)
        print(f"✓ Created: {path.relative_to(PROJECT_ROOT)} ({label})")

    print("\n✅ Done! Next steps:")
    print("1. php artisan migrate")
    print(f"2. php artisan db:seed --class={model}Seeder")
    print(f"3. Add route: Route::resource('{table}', {model}Controller::class);")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled by user.")
    except Exception as e:
        print(f"\nError: {e}")