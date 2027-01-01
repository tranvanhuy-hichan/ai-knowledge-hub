import ast
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / "apps/api/src/knowledgehub"
FORBIDDEN = {
    "services": ("fastapi", "sqlalchemy", "httpx", "knowledgehub.app", "knowledgehub.integrations"),
    "repositories": ("fastapi", "knowledgehub.app"),
    "routers": ("sqlalchemy",),
    "models": ("fastapi", "knowledgehub.app", "knowledgehub.integrations"),
}


def _imports(path: Path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            yield node.module


def test_each_layer_keeps_to_itself():
    violations = []
    for path in (SOURCE / "modules").rglob("*.py"):
        for name in _imports(path):
            banned = FORBIDDEN.get(path.parent.name, ())
            if any(name == item or name.startswith(item + ".") for item in banned):
                violations.append(f"{path.relative_to(SOURCE)} imports {name}")
    assert not violations, "\n".join(violations)


def test_common_knows_no_feature():
    for path in (SOURCE / "common").rglob("*.py"):
        for name in _imports(path):
            assert not name.startswith(("knowledgehub.modules", "knowledgehub.app")), path
