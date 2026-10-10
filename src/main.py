"""
CLI entry point for BioSyn Experiment Report Generator.

Usage:
    python -m src.main create ./my_experiment
    python -m src.main import ./data.xlsx --project ./my_experiment
    python -m src.main analyze --project ./my_experiment
    python -m src.main export --project ./my_experiment --format html
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import List

from .project import ExperimentProject
from .stats_engine import descriptive_stats, t_test_independent
from .figures import generate_figures
from .report import ReportGenerator, TaggedObservation

logger = logging.getLogger(__name__)


def setup_logging(verbose: bool = False) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )


def cmd_create(args: argparse.Namespace) -> int:
    proj = ExperimentProject(args.project_dir)
    proj.create()
    print(f"Project created at: {args.project_dir.resolve()}")
    print("  raw/         (put input data here)")
    print("  processed/   (intermediate results)")
    print("  figures/     (generated charts)")
    print("  notes/       (your notes)")
    print("  reports/     (generated reports)")
    return 0


def cmd_import(args: argparse.Namespace) -> int:
    proj = ExperimentProject(args.project)
    proj.load()
    ds = proj.import_data(args.input_file, name=args.name)
    print(f"Imported: {ds.name} ({ds.row_count} rows × {ds.column_count} cols)")
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    """Basic analysis: read CSV, compute stats per column, generate figures."""
    proj = ExperimentProject(args.project)
    proj.load()

    if not proj.datasets:
        print("No datasets imported. Run 'import' first.")
        return 1

    # Find the first raw CSV
    raw_dir = proj.root / "raw"
    csv_files = list(raw_dir.glob("*.csv"))
    if not csv_files:
        print("No CSV files in raw/. Import data first.")
        return 1

    import csv
    data: dict[str, list[float]] = {}
    with open(csv_files[0], "r", encoding="utf-8", errors="replace") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            for k, v in row.items():
                try:
                    data.setdefault(k, []).append(float(v))
                except (ValueError, TypeError):
                    pass

    # Compute stats for numeric columns
    stats_summary = []
    for col, vals in data.items():
        if len(vals) >= 2:
            s = descriptive_stats(vals, label=col)
            stats_summary.append(s)
            print(f"  {col}: n={s.n}, mean={s.mean:.3f}, SD={s.std:.3f}")

    # Generate figures
    fig_dir = proj.root / "figures"
    figures = generate_figures(data, fig_dir)

    # Build report
    report = ReportGenerator(project_name=args.project.name)
    sec1 = report.add_section("Experiment Overview",
                              f"Project: {args.project.name}\nDatasets: {len(proj.datasets)}")
    sec2 = report.add_section("Input Data",
                              f"Source: {csv_files[0].name}\nRows: {sum(len(v) for v in data.values())}")
    sec3 = report.add_section("Methods / Calculations",
                              "Descriptive statistics: mean, SD, SEM, CV%, 95% CI")

    sec4 = report.add_section("Data QC")
    for s in stats_summary:
        sec4.observations.append(TaggedObservation(
            observation_id=f"O-{s.label}",
            level="FACT",
            text=f"{s.label}: n={s.n}, mean={s.mean:.3f}±{s.sem:.3f}, "
                 f"CV={s.cv:.2f}%",
            source=csv_files[0].name,
            metric=s.label,
        ))

    sec5 = report.add_section("Results")
    for fig in figures:
        sec5.figures.append(str(fig.name))

    sec6 = report.add_section("Limitations",
                               "Computational results based on supplied data. "
                               "QC thresholds and statistical interpretation "
                               "should be reviewed by the researcher.")

    # Export
    report_name = proj.next_report_name()
    reports_dir = proj.root / "reports"
    report.export_html(reports_dir / f"{report_name}.html")
    report.export_markdown(reports_dir / f"{report_name}.md")

    print(f"\nReport generated: {report_name}")
    print(f"  HTML: {reports_dir / report_name}.html")
    print(f"  Markdown: {reports_dir / report_name}.md")
    return 0


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="biosyn-report",
        description="BioSyn Experiment Report Generator — structured lab reports.",
        epilog="Built by BioSyn Inc. — https://biosyn-inc.com/",
    )
    sub = parser.add_subparsers(dest="command")

    p_create = sub.add_parser("create", help="Create a new project")
    p_create.add_argument("project_dir", type=Path, help="Project directory")

    p_import = sub.add_parser("import", help="Import a data file")
    p_import.add_argument("input_file", type=Path)
    p_import.add_argument("--project", type=Path, required=True)
    p_import.add_argument("--name", default="")

    p_analyze = sub.add_parser("analyze", help="Analyze imported data")
    p_analyze.add_argument("--project", type=Path, required=True)

    p_export = sub.add_parser("export", help="Export report")
    p_export.add_argument("--project", type=Path, required=True)
    p_export.add_argument("--format", choices=["html", "markdown"], default="html")

    parser.add_argument("--verbose", "-v", action="store_true")
    args = parser.parse_args(argv)

    setup_logging(args.verbose)

    if args.command == "create":
        return cmd_create(args)
    elif args.command == "import":
        return cmd_import(args)
    elif args.command == "analyze":
        return cmd_analyze(args)
    elif args.command == "export":
        print("Use 'analyze' to generate a report.")
        return 0
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
