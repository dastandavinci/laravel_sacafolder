import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.pluralizer import singularize

def _build_columns(fields, singular):
    headers = []
    columns = []
    for field, (ftype, mods) in fields.items():
        if field in {"created_at", "updated_at", "deleted_at"}:
            continue
        label = field.replace("_", " ").title()
        headers.append(f"                            <th>{label}</th>")

        if ftype == "boolean":
            columns.append(f"""                            <td>
                                @if(${singular}->{field})
                                    <span class='badge bg-success'>Yes</span>
                                @else
                                    <span class='badge bg-danger'>No</span>
                                @endif
                            </td>""")
        elif field.endswith("_id"):
            rel = field[:-3]
            columns.append(f"                            <td>{{{{ ${singular}->{rel}?->name ?? 'N/A' }}}}</td>")
        else:
            columns.append(f"                            <td>{{{{ ${singular}->{field} }}}}</td>")
    return "\n".join(headers), "\n".join(columns)


def generate_index_view(model: str, table: str, fields) -> str:
    singular = singularize(table)
    model_lower = model.lower()
    headers_html, columns_html = _build_columns(fields, singular)
    
    template = """@extends('layouts.app')

@section('title', '{model}s')

@section('content')
<div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
        <h1>{model}s</h1>
        <a href="{{{{ route('{table}.create') }}}}" class="btn btn-primary">Add New</a>
    </div>

    @if(session('success'))
        <div class="alert alert-success">{{{{ session('success') }}}}</div>
    @endif

    <div class="card">
        <div class="card-body p-0">
            @if(${table}->isEmpty())
                <p class="text-center py-4 text-muted">No {model_lower}s found.</p>
            @else
                <table class="table mb-0">
                    <thead>
                        <tr>
                            <th>ID</th>
{headers_html}
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        @foreach(${table} as ${singular})
                        <tr>
                            <td>{{{{ ${singular}->id }}}}</td>
{columns_html}
                            <td>
                                <a href="{{{{ route('{table}.show', ${singular}) }}}}" class="btn btn-sm btn-outline-info">View</a>
                                <a href="{{{{ route('{table}.edit', ${singular}) }}}}" class="btn btn-sm btn-outline-warning">Edit</a>
                                <form action="{{{{ route('{table}.destroy', ${singular}) }}}}" method="POST" style="display:inline;">
                                    @csrf @method('DELETE')
                                    <button type="submit" class="btn btn-sm btn-outline-danger"
                                            onclick="return confirm('Delete this?')">Delete</button>
                                </form>
                            </td>
                        </tr>
                        @endforeach
                    </tbody>
                </table>
            @endif
        </div>
    </div>
</div>
@endsection
"""
    return template.format(
        model=model,
        model_lower=model_lower,
        table=table,
        singular=singular,
        headers_html=headers_html,
        columns_html=columns_html
    )


def generate_create_view(model: str, table: str, fields) -> str:
    form_elements = []
    for field, (ftype, mods) in fields.items():
        if field in {"id", "created_at", "updated_at", "deleted_at"}:
            continue
        label = field.replace("_", " ").title()
        required = "required" if "nullable" not in mods else ""
        old_val = f"old('{field}')"

        if ftype == "text":
            el = f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <textarea class="form-control" id="{field}" name="{field}" rows="3" {required}>{{{{ {old_val} }}}}</textarea>
            @error('{field}')<div class="text-danger">{{{{ $message }}}}</div>@enderror
        </div>"""
        elif ftype == "boolean":
            el = f"""        <div class="mb-3 form-check">
            <input type="checkbox" class="form-check-input" id="{field}" name="{field}" value="1"
                   {{{{ {old_val} ? 'checked' : '' }}}}>
            <label class="form-check-label" for="{field}">{label}</label>
            @error('{field}')<div class="text-danger">{{{{ $message }}}}</div>@enderror
        </div>"""
        # ... add other field types similarly ...
        else:
            el = f"""        <div class="mb-3">
            <label for="{field}" class="form-label">{label}</label>
            <input type="text" class="form-control" id="{field}" name="{field}"
                   value="{{{{ {old_val} }}}}" {required}>
            @error('{field}')<div class="text-danger">{{{{ $message }}}}</div>@enderror
        </div>"""
        form_elements.append(el)

    form_body = "\n".join(form_elements)
    
    template = """@extends('layouts.app')

@section('title', 'Create {model}')

@section('content')
<div class="container py-4">
    <h1>Create {model}</h1>

    <form action="{{{{ route('{table}.store') }}}}" method="POST">
        @csrf
{form_body}
        <button type="submit" class="btn btn-primary">Save</button>
        <a href="{{{{ route('{table}.index') }}}}" class="btn btn-secondary">Cancel</a>
    </form>
</div>
@endsection
"""
    return template.format(
        model=model,
        table=table,
        form_body=form_body
    )