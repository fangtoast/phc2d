"""Check the dependency boundaries of migrated domain code and research workflows."""

import ast
import csv
from importlib.util import resolve_name
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src" / "phc2d"
FLAT_MODULE_MAPS = Path(__file__).resolve().parent / "fixtures" / "flat_module_migration"
FLAT_FAMILIES = (
    ("inverse", "differentiable"),
    ("data", "gap"),
    ("forward", "full_cell"),
)
LEGACY_MAIN_FORWARDERS = {
    "if __name__ == '__main__':\n    main()",
    "if __name__ == '__main__':\n    raise SystemExit(main())",
}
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


def _flat_module_map(family: str) -> list[dict[str, str]]:
    with (FLAT_MODULE_MAPS / f"{family}.tsv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def test_flat_module_maps_cover_each_current_source_once():
    for domain, family in FLAT_FAMILIES:
        rows = _flat_module_map(family)
        sources = [row["source"] for row in rows]
        expected = {
            f"phc2d.{domain}.{path.stem}"
            for path in (SOURCE / domain).glob(f"{family}_*.py")
        }
        assert expected == set(sources), (domain, family, expected ^ set(sources))
        assert len(sources) == len(set(sources)), (domain, family)
        for row in rows:
            assert row["compatibility"].strip(), row
            assert row["destination"].strip(), row
            if family != "gap":
                continue
            disposition = row["disposition"]
            if disposition in {"workflow_planned", "split_planned", "workflow_facade"}:
                assert "phc2d.workflows." in row["destination"], row
            elif disposition == "domain_keep":
                assert row["destination"] == row["source"], row
            else:
                assert disposition == "archive_candidate" and row["destination"] == "Git history", row


def test_migrated_flat_modules_only_forward_to_mapped_owners():
    for domain, family in FLAT_FAMILIES:
        for row in _flat_module_map(family):
            if family == "gap" and row["disposition"] != "workflow_facade":
                continue
            module = row["source"].rsplit(".", 1)[1]
            path = SOURCE / domain / f"{module}.py"
            imported = []
            for stmt in ast.parse(path.read_text(encoding="utf-8")).body:
                if isinstance(stmt, ast.ImportFrom):
                    assert stmt.level == 0 and stmt.module, path
                    imported.append(stmt.module)
                elif isinstance(stmt, ast.Assign):
                    assert len(stmt.targets) == 1 and ast.unparse(stmt.targets[0]) == "__all__", path
                    exports = ast.literal_eval(stmt.value)
                    assert isinstance(exports, (list, tuple)), path
                    assert all(isinstance(name, str) for name in exports), path
                elif isinstance(stmt, ast.If):
                    assert ast.unparse(stmt) in LEGACY_MAIN_FORWARDERS, path
                else:
                    assert (
                        isinstance(stmt, ast.Expr)
                        and isinstance(stmt.value, ast.Constant)
                        and isinstance(stmt.value.value, str)
                    ), (path, ast.unparse(stmt))

            assert imported == row["destination"].split(" | "), (path, imported)
            workflow = any(name.startswith("phc2d.workflows.") for name in imported)
            assert row["disposition"] == ("workflow_facade" if workflow else "domain_facade")
            for name in imported:
                assert name.startswith("phc2d."), (path, name)
                owner = SOURCE.joinpath(*name.split(".")[1:])
                assert owner.with_suffix(".py").is_file() or (owner / "__init__.py").is_file(), name


def test_differentiable_legacy_namespace_covers_the_recursive_source_scan():
    mapped = {
        SOURCE.joinpath(*row["source"].split(".")[1:]).with_suffix(".py")
        for row in _flat_module_map("differentiable")
    }
    # This older data alias is kept lazy because the inverse rasterizer loads Torch.
    data_alias = SOURCE / "data" / "differentiable_fourier.py"
    actual = set(SOURCE.rglob("differentiable_*.py"))
    assert actual == mapped | {data_alias}, actual ^ (mapped | {data_alias})

    body = ast.parse(data_alias.read_text(encoding="utf-8")).body
    _, future, annotations, wrapper = body
    assert isinstance(future, ast.ImportFrom) and future.module == "__future__"
    assert isinstance(annotations, ast.ImportFrom) and annotations.module == "typing"
    assert isinstance(wrapper, ast.FunctionDef) and wrapper.name == "fourier_material_weight"
    _, owner, forward = wrapper.body
    assert isinstance(owner, ast.ImportFrom) and owner.module == "phc2d.inverse.parameterizations.fourier"
    assert [(alias.name, alias.asname) for alias in owner.names] == [("fourier_material_weight", "rasterize")]
    assert isinstance(forward, ast.Return) and isinstance(forward.value, ast.Call)
    assert isinstance(forward.value.func, ast.Name) and forward.value.func.id == "rasterize"
