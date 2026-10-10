"""
Figure generation — auto-generate charts from structured data.

All figures are generated from data, not from AI-generated text.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


def generate_figures(
    data: Dict[str, List[float]],
    output_dir: Path,
    figure_type: str = "auto",
) -> List[Path]:
    """
    Generate figures from structured data.

    Args:
        data: Dict of series_name -> list of numeric values.
        output_dir: Directory to save figure images.
        figure_type: 'auto' | 'bar' | 'line' | 'scatter' | 'box' | 'histogram'

    Returns:
        List of paths to generated figure files.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    figures: List[Path] = []

    try:
        import matplotlib
        matplotlib.use("Agg")  # non-interactive backend
        import matplotlib.pyplot as plt
    except ImportError:
        logger.warning("matplotlib not available — skipping figure generation")
        return figures

    names = list(data.keys())
    values = list(data.values())

    # Bar chart of means
    if figure_type in ("auto", "bar") and len(names) > 0:
        fig, ax = plt.subplots(figsize=(8, 5))
        means = [sum(v) / len(v) if v else 0 for v in values]
        bars = ax.bar(names, means, color=["#4472C4", "#ED7D31", "#A5A5A5",
                                            "#FFC000", "#5B9BD5", "#70AD47"])
        ax.set_ylabel("Value (mean)")
        ax.set_title("Group Means")
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        path = output_dir / "figure_bar_means.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        figures.append(path)

    # Histogram for first series
    if figure_type in ("auto", "histogram") and values and len(values[0]) > 5:
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(values[0], bins=15, color="#4472C4", edgecolor="white")
        ax.set_xlabel(names[0] if names else "Value")
        ax.set_ylabel("Frequency")
        ax.set_title(f"Distribution: {names[0] if names else 'Series 1'}")
        fig.tight_layout()
        path = output_dir / "figure_histogram.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        figures.append(path)

    # Box plot
    if figure_type in ("auto", "box") and len(names) >= 2:
        fig, ax = plt.subplots(figsize=(8, 5))
        bp = ax.boxplot(values)
        ax.set_xticks(range(1, len(names) + 1))
        ax.set_xticklabels(names, rotation=45, ha="right")
        ax.set_ylabel("Value")
        ax.set_title("Box Plot by Group")
        fig.tight_layout()
        path = output_dir / "figure_boxplot.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        figures.append(path)

    logger.info("Generated %d figure(s) in %s", len(figures), output_dir)
    return figures
