"""Lightweight CLI adapter for the diffusion pilot stages.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from pathlib import Path
from typing import Any


def configure_demo(parent: Any) -> None:
    demo = parent.add_parser("diffusion-demo", help="Run an INV-GEN-001 diffusion pilot stage.")
    demo.add_argument("--config", type=Path, help="Run a budgeted stage sequence from YAML.")
    demo.set_defaults(command="inverse diffusion-demo")
    stages = demo.add_subparsers(dest="demo_stage")
    geometry = stages.add_parser("geometry", help="Generate the grouped geometry dataset.")
    geometry.add_argument("--output", type=Path, required=True)
    geometry.add_argument("--seed", type=int, default=20261117)
    geometry.add_argument("--bases-per-family", type=int, default=100)
    geometry.add_argument("--views-per-base", type=int, default=10)
    geometry_audit = stages.add_parser("geometry-audit", help="Audit geometry data and render a gallery.")
    geometry_audit.add_argument("--dataset", type=Path, required=True)
    geometry_audit.add_argument("--output", type=Path, required=True)
    training = stages.add_parser("train", help="Train an unconditional DDPM.")
    training.add_argument("--config", type=Path, required=True)
    training.add_argument("--data", type=Path, required=True)
    training.add_argument("--output", type=Path, required=True)
    training.add_argument("--family")
    training.add_argument("--resume", action="store_true")
    sampling = stages.add_parser("sample", help="Sample a trained DDPM checkpoint.")
    sampling.add_argument("--checkpoint", type=Path, required=True)
    sampling.add_argument("--output", type=Path, required=True)
    sampling.add_argument("--count", type=int, default=128)
    sampling.add_argument("--seed", type=int, default=17)
    sampling.add_argument("--device")
    sampling.add_argument("--batch-size", type=int, default=8)
    sampling.add_argument("--clip-x0", action="store_true")
    sampling.add_argument("--variance-type", choices=("fixed_large", "posterior"), default="fixed_large")
    selection = stages.add_parser("select", help="Audit and lock candidates.")
    selection.add_argument("--source", type=Path, required=True)
    selection.add_argument("--training-data", type=Path, required=True)
    selection.add_argument("--output", type=Path, required=True)
    selection.add_argument("--budget", type=int, default=20)
    random = stages.add_parser("random", help="Generate independent random baseline candidates.")
    random.add_argument("--output", type=Path, required=True)
    random.add_argument("--seed", type=int, default=20261118)
    labels = stages.add_parser("labels", help="Compute MPB labels for analytic pilot geometry.")
    labels.add_argument("--dataset", type=Path, required=True)
    labels.add_argument("--output", type=Path, required=True)
    labels.add_argument("--workers", type=int, default=1)
    labels.add_argument("--per-family", type=int, default=100)
    coarse = stages.add_parser("coarse", help="Run full-BZ MPB on locked binary masks.")
    coarse.add_argument("--input", type=Path, required=True)
    coarse.add_argument("--output", type=Path, required=True)
    coarse.add_argument("--workers", type=int, default=1)
    refinement_selection = stages.add_parser("select-refine", help="Freeze candidates for numerical refinement.")
    refinement_selection.add_argument("--input", type=Path, required=True)
    refinement_selection.add_argument("--scores", type=Path, required=True)
    refinement_selection.add_argument("--output", type=Path, required=True)
    refinement_selection.add_argument("--limit", type=int, default=2)
    reference = stages.add_parser("reference", help="Freeze an existing reference mask.")
    reference.add_argument("--dataset", type=Path, required=True)
    reference.add_argument("--output", type=Path, required=True)
    refine = stages.add_parser("refine", help="Run BZ and resolution refinement on one mask.")
    refine.add_argument("--mask", type=Path, required=True)
    refine.add_argument("--output", type=Path, required=True)
    refine.add_argument("--tolerance", type=float, default=5e-4)
    refine_selected = stages.add_parser("refine-selected", help="Refine every mask in a frozen selection.")
    refine_selected.add_argument("--selection-dir", type=Path, required=True)
    refine_selected.add_argument("--output", type=Path, required=True)
    refine_selected.add_argument("--tolerance", type=float, default=5e-4)
    report = stages.add_parser("report", help="Render a verified candidate and MPB band diagram.")
    report.add_argument("--mask", type=Path, required=True)
    report.add_argument("--refinement-dir", type=Path, required=True)
    report.add_argument("--output", type=Path, required=True)
    report.add_argument("--selection", type=Path)
    report.add_argument("--scores", type=Path)
    report_selected = stages.add_parser("report-selected", help="Render reports for frozen refined candidates.")
    report_selected.add_argument("--selection-dir", type=Path, required=True)
    report_selected.add_argument("--refinement-dir", type=Path, required=True)
    report_selected.add_argument("--output", type=Path, required=True)
    report_selected.add_argument("--selection", type=Path)
    report_selected.add_argument("--scores", type=Path)
    summary = stages.add_parser("summary", help="Aggregate pilot results and candidate gallery.")
    summary.add_argument("--output", type=Path, required=True)
    for method in ("ddpm", "random"):
        summary.add_argument(f"--{method}-selection", type=Path)
        summary.add_argument(f"--{method}-coarse", type=Path)
        summary.add_argument(f"--{method}-refinement-dir", type=Path)
        summary.add_argument(f"--{method}-refinement-selection", type=Path)
    summary.add_argument("--checkpoint", type=Path)
    summary.add_argument("--training-dir", type=Path)
    summary.add_argument("--resource-ledger", type=Path)
    summary.add_argument("--labels", type=Path)
    summary.add_argument("--geometry-audit", type=Path)
    summary.add_argument("--reference-refinement", type=Path)
    for parser in (labels, coarse, reference, refine, refine_selected):
        parser.add_argument("--lower-band", type=int, default=4)
        parser.add_argument("--frequency", type=float, default=0.57)
    for parser in (geometry, geometry_audit, training, sampling, selection, random, labels, coarse, refinement_selection, reference, refine, refine_selected, report, report_selected, summary):
        parser.set_defaults(command="inverse diffusion-demo")


def run_demo(ns: Any) -> None:
    if ns.demo_stage is None:
        if ns.config is None:
            raise SystemExit("diffusion-demo requires --config or a stage subcommand")
        import json
        from phc2d.workflows.inverse.diffusion_pilot.pipeline import run_pipeline

        result = run_pipeline(ns.config)
        print(json.dumps(result, indent=2))
        if result["status"] != "complete":
            raise SystemExit(2)
    elif ns.demo_stage == "geometry":
        from phc2d.data.generative_geometry import generate_pilot_dataset

        print(generate_pilot_dataset(ns.output, seed=ns.seed, bases_per_family=ns.bases_per_family,
                                     views_per_base=ns.views_per_base))
    elif ns.demo_stage == "geometry-audit":
        from phc2d.data.generative_geometry import inspect_pilot_dataset

        print(inspect_pilot_dataset(ns.dataset, ns.output))
    elif ns.demo_stage == "train":
        from phc2d.inverse.generative.diffusion_prior import train

        print(train(ns.config, ns.data, ns.output, ns.family, resume=ns.resume))
    elif ns.demo_stage == "sample":
        from phc2d.inverse.generative.diffusion_prior import sample

        sample(ns.checkpoint, ns.output, ns.count, ns.seed, ns.device, batch_size=ns.batch_size,
               clip_x0=ns.clip_x0, variance_type=ns.variance_type)
        print(ns.output)
    elif ns.demo_stage == "select":
        from phc2d.inverse.generative.mask_selection import freeze_candidates

        result = freeze_candidates(ns.source, ns.training_data, ns.output, ns.budget)
        print(f"selected {result['selected_count']} candidates: {ns.output}")
    elif ns.demo_stage == "random":
        from phc2d.inverse.generative.mask_selection import generate_random_baseline

        print(generate_random_baseline(ns.output, ns.seed))
    elif ns.demo_stage == "summary":
        import json
        from phc2d.workflows.inverse.diffusion_pilot.summary import build_summary

        ddpm = sorted(ns.ddpm_refinement_dir.glob("*/refinement.json")) if ns.ddpm_refinement_dir and ns.ddpm_refinement_dir.is_dir() else []
        random = sorted(ns.random_refinement_dir.glob("*/refinement.json")) if ns.random_refinement_dir and ns.random_refinement_dir.is_dir() else []
        result = build_summary(ns.output, ddpm_selection=ns.ddpm_selection, ddpm_coarse=ns.ddpm_coarse,
                               ddpm_refinements=ddpm, ddpm_refinement_selection=ns.ddpm_refinement_selection,
                               random_selection=ns.random_selection, random_coarse=ns.random_coarse,
                               random_refinements=random, random_refinement_selection=ns.random_refinement_selection,
                               checkpoint=ns.checkpoint, training_dir=ns.training_dir, resource_ledger=ns.resource_ledger,
                               labels=ns.labels, geometry_audit=ns.geometry_audit,
                               reference_refinement=ns.reference_refinement)
        print(json.dumps({"status": result["status"], "output": str(ns.output)}))
    elif ns.demo_stage in {"report", "report-selected"}:
        import json
        from phc2d.workflows.inverse.diffusion_pilot.replay_report import render_report

        if ns.demo_stage == "report":
            print(json.dumps(render_report(ns.mask, ns.refinement_dir, ns.output,
                                           selection_path=ns.selection, scores_path=ns.scores), indent=2))
        else:
            rows = json.loads((ns.selection_dir / "selection.json").read_text(encoding="utf-8"))["selected"]
            ns.output.mkdir(parents=True, exist_ok=True)
            results = []
            for row in rows:
                result = render_report(ns.selection_dir / row["mask_file"], ns.refinement_dir / row["coarse_id"],
                                       ns.output / row["coarse_id"], selection_path=ns.selection,
                                       scores_path=ns.scores)
                results.append({"candidate_id": row["candidate_id"], "result": result})
            temporary = ns.output / "summary.tmp"
            temporary.write_text(json.dumps({"reports": results}, indent=2) + "\n", encoding="utf-8")
            temporary.replace(ns.output / "summary.json")
    else:
        import json
        from phc2d.replay import generated_masks as generative_mpb

        if ns.demo_stage == "labels":
            result = generative_mpb.label_dataset(ns.dataset, ns.output, ns.workers, ns.per_family,
                                                   lower_band=ns.lower_band, frequency=ns.frequency)
        elif ns.demo_stage == "coarse":
            result = generative_mpb.coarse_masks(ns.input, ns.output, ns.workers,
                                                  lower_band=ns.lower_band, frequency=ns.frequency)
        elif ns.demo_stage == "select-refine":
            result = generative_mpb.select_for_refinement(ns.input, ns.scores, ns.output, limit=ns.limit)
        elif ns.demo_stage == "reference":
            result = generative_mpb.select_reference(ns.dataset, ns.output,
                                                      lower_band=ns.lower_band, frequency=ns.frequency)
        elif ns.demo_stage == "refine":
            import numpy as np

            result = generative_mpb.refine_mask(np.load(ns.mask, allow_pickle=False), ns.output,
                                                 lower_band=ns.lower_band, frequency=ns.frequency,
                                                 tolerance=ns.tolerance)
        else:
            import numpy as np

            selected = json.loads((ns.selection_dir / "selection.json").read_text(encoding="utf-8"))["selected"]
            ns.output.mkdir(parents=True, exist_ok=True)
            result = {"selected": []}
            for row in selected:
                mask = np.load(ns.selection_dir / row["mask_file"], allow_pickle=False)
                value = generative_mpb.refine_mask(mask, ns.output / row["coarse_id"],
                                                   lower_band=ns.lower_band, frequency=ns.frequency,
                                                   tolerance=ns.tolerance)
                result["selected"].append({"candidate_id": row["candidate_id"], "result": value})
            temporary = ns.output / "summary.tmp"
            temporary.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            temporary.replace(ns.output / "summary.json")
        print(json.dumps(result, indent=2))
