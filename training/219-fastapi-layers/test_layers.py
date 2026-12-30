import ast
from pathlib import Path

import pytest

FORBIDDEN = {
    "order_rules.py": {"fastapi", "psycopg", "db", "jobs", "models", "order_store", "order_service", "orders"},
    "order_store.py": {"fastapi", "jobs", "models", "order_service", "orders"},
    "order_service.py": {"fastapi", "db", "models", "orders"},
}


def read_imports(name):
    found = set()
    for node in ast.walk(ast.parse(Path(name).read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found |= {alias.name.split(".")[0] for alias in node.names}
        if isinstance(node, ast.ImportFrom):
            found.add(node.module.split(".")[0])
    return found


@pytest.mark.parametrize("name", FORBIDDEN)
def test_inside_does_not_import_outside(name):
    assert read_imports(name) & FORBIDDEN[name] == set()
