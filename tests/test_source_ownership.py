"""Check the dependency boundaries of migrated domain code and research workflows."""

import ast
from importlib.util import resolve_name
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src" / "phc2d"
ALGORITHMS = (
    "models", "forward/training", "forward/evaluation", "forward/field_prediction",
    "forward/losses", "inverse/feedback", "inverse/parameterizations",
    "inverse/objectives", "inverse/search", "inverse/diagnostics", "inverse/generative",
    "surrogates", "physics", "training",
)


def imports(path):
    module = ".".join(("phc2d", *path.relative_to(SOURCE).with_suffix("").parts))
    package = module.rpartition(".")[0]
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, None
        elif isinstance(node, ast.ImportFrom):
            base = "." * node.level + (node.module or "")
            base = resolve_name(base, package) if node.level else base
            for alias in node.names:
                yield base + "." + alias.name, alias.name


# These two pre-migration public calls live in the diagnostics package facade.
LEGACY_DIAGNOSTICS = {
    "phc2d.workflows.inverse.design_diagnostics.candidate_gates.run_inverse_diagnose",
    "phc2d.workflows.inverse.design_diagnostics.design_trace.run_inverse_design_diagnostic",
}


def test_algorithms_do_not_depend_on_experiment_workflows():
    violations = []
    for directory in ALGORITHMS:
        for path in (SOURCE / directory).rglob("*.py"):
            for target, _ in imports(path):
                if path == SOURCE / "inverse/diagnostics/__init__.py" and target in LEGACY_DIAGNOSTICS:
                    continue
                if target == "phc2d.workflows" or target.startswith("phc2d.workflows."):
                    violations.append((path.relative_to(SOURCE), target))
    assert not violations, violations


def test_workflows_do_not_borrow_another_experiments_private_operations():
    violations = []
    for path in (SOURCE / "workflows").rglob("*.py"):
        parts = path.relative_to(SOURCE).parts
        for target, name in imports(path):
            target_parts = target.split(".")
            if (target_parts[:2] == ["phc2d", "workflows"] and len(target_parts) >= 6
                    and list(parts[1:3]) != target_parts[2:4]
                    and (any(p.startswith("_") for p in target_parts[4:]) or name == "*")):
                violations.append((path.relative_to(SOURCE), target))
    assert not violations, violations


def test_historical_plotting_namespace_only_reexports_renderers():
    for path in (SOURCE / "plotting").glob("*.py"):
        for stmt in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(stmt, ast.ImportFrom):
                assert stmt.module and stmt.module.startswith("phc2d.plot"), path
            elif isinstance(stmt, ast.Assign):
                assert all(isinstance(t, ast.Name) and t.id == "__all__" for t in stmt.targets), path
            else:
                assert isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant), path
