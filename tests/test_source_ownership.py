"""Check the dependency boundaries of migrated domain code and research workflows."""

import ast
from importlib.util import resolve_name
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src" / "phc2d"
ALGORITHMS = (
    "models", "forward/training", "forward/evaluation", "forward/field_prediction",
    "forward/losses", "inverse/feedback", "inverse/parameterizations",
    "inverse/objectives", "inverse/search", "inverse/diagnostics", "inverse/generative",
    "surrogates", "physics", "training", "plot", "replay",
)

# Pre-migration exports that still point at their canonical owners.
LEGACY_IMPORTS = {
    "inverse/diagnostics/__init__.py": {
        "phc2d.workflows.inverse.design_diagnostics.candidate_gates.run_inverse_diagnose",
        "phc2d.workflows.inverse.design_diagnostics.design_trace.run_inverse_design_diagnostic",
    },
    "plot/full_cell_gallery.py": {
        "phc2d.workflows.physics.eigenfield_gallery.GalleryDataset",
        "phc2d.workflows.physics.eigenfield_gallery.GapEdgeSelection",
        "phc2d.workflows.physics.eigenfield_gallery.build_full_cell_sample_gallery",
        "phc2d.workflows.physics.eigenfield_gallery.infer_full_cell_stratum",
        "phc2d.workflows.physics.eigenfield_gallery.select_largest_gap_edge",
        "phc2d.workflows.physics.eigenfield_gallery.select_stratified_test_indices",
    },
    "plot/full_cell_scattering.py": {
        "phc2d.workflows.physics.scattering_gallery.build_full_cell_scattering_gallery",
    },
    "plot/full_cell_surrogate_physics.py": {
        "phc2d.workflows.physics.surrogate_response.build_full_cell_surrogate_physics",
        "phc2d.workflows.physics.surrogate_response.paired_bootstrap_mean_difference",
        "phc2d.workflows.physics.surrogate_response.response_difference_metrics",
        "phc2d.workflows.physics.surrogate_response.select_quantile_positions",
    },
    "training/__init__.py": {"phc2d.forward.training.config.ForwardTrainingConfig"},
    "training/config.py": {"phc2d.forward.training.config.ForwardTrainingConfig"},
}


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


def test_domain_modules_do_not_depend_on_experiment_workflows_or_forward_training():
    violations = []
    for directory in ALGORITHMS:
        forbidden = ("phc2d.workflows",)
        if directory == "training":
            forbidden += ("phc2d.forward.training",)
        for path in (SOURCE / directory).rglob("*.py"):
            relative_path = path.relative_to(SOURCE).as_posix()
            allowed = LEGACY_IMPORTS.get(relative_path, ())
            for target, _ in imports(path):
                if target not in allowed and any(
                    target == prefix or target.startswith(prefix + ".") for prefix in forbidden
                ):
                    violations.append((relative_path, target))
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
