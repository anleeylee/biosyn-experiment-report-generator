"""
Report generation — structured experiment reports with provenance binding.

Anti-hallucination: every factual claim is tagged as FACT / CALCULATION /
OBSERVATION / INTERPRETATION / HYPOTHESIS.
"""

from __future__ import annotations

import html
import logging
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

# Confidence / evidence levels
LEVELS = ["FACT", "CALCULATION", "OBSERVATION", "INTERPRETATION", "HYPOTHESIS"]


@dataclass
class TaggedObservation:
    """An observation or conclusion with evidence binding."""
    observation_id: str
    level: str               # FACT | CALCULATION | OBSERVATION | INTERPRETATION | HYPOTHESIS
    text: str
    source: str = ""         # dataset / column / row reference
    metric: str = ""
    group: str = ""


@dataclass
class ReportSection:
    """A section in the report."""
    title: str
    content: str = ""
    observations: List[TaggedObservation] = field(default_factory=list)
    figures: List[str] = field(default_factory=list)


class ReportGenerator:
    """Generate structured experiment reports."""

    DEFAULT_SECTIONS = [
        "Experiment Overview",
        "Input Data",
        "Methods / Calculations",
        "Data QC",
        "Results",
        "Tables",
        "Figures",
        "Interpretation Notes",
        "Limitations",
        "Appendix",
    ]

    def __init__(self, project_name: str = "Experiment Report") -> None:
        self.project_name = project_name
        self.sections: List[ReportSection] = []
        self.generated_time = time.strftime("%Y-%m-%d %H:%M:%S")

    def add_section(self, title: str, content: str = "") -> ReportSection:
        """Add a report section."""
        s = ReportSection(title=title, content=content)
        self.sections.append(s)
        return s

    def export_html(self, path: Path) -> None:
        """Export report as standalone HTML."""
        path.parent.mkdir(parents=True, exist_ok=True)

        sections_html = ""
        for s in self.sections:
            obs_html = ""
            for obs in s.observations:
                color = {
                    "FACT": "#28a745", "CALCULATION": "#17a2b8",
                    "OBSERVATION": "#ffc107", "INTERPRETATION": "#fd7e14",
                    "HYPOTHESIS": "#6c757d",
                }.get(obs.level, "#333")
                obs_html += f"""
                <div style="border-left:3px solid {color};padding-left:1rem;margin:.5rem 0">
                    <span style="color:{color};font-weight:bold;font-size:.85em">[{obs.level}]</span>
                    {html.escape(obs.text)}
                    <br><small style="color:#6c757d">{obs.observation_id}: {obs.source}</small>
                </div>"""

            fig_html = ""
            for fig_path in s.figures:
                fig_html += f'<img src="{html.escape(fig_path)}" style="max-width:100%;margin:1rem 0">\n'

            sections_html += f"""
            <section>
                <h2>{html.escape(s.title)}</h2>
                <p>{html.escape(s.content)}</p>
                {obs_html}
                {fig_html}
            </section>"""

        report = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{html.escape(self.project_name)}</title>
<style>
body {{ font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; background: #f8f9fa; }}
h1 {{ color: #2c3e50; border-bottom: 2px solid #4472C4; padding-bottom: .5rem; }}
h2 {{ color: #34495e; margin-top: 2rem; }}
section {{ background: white; padding: 1.5rem; margin: 1rem 0; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,.1); }}
.footer {{ margin-top: 2rem; font-size: .85rem; color: #6c757d; }}
</style>
</head>
<body>
<h1>{html.escape(self.project_name)}</h1>
<p><em>Generated {self.generated_time} by BioSyn Experiment Report Generator.</em></p>
{sections_html}
<div class="footer">
<p><strong>Disclaimer:</strong> Computational results are based on the supplied datasets and configured analytical parameters. They should be reviewed by the researcher and interpreted in the context of the experimental design and applicable laboratory procedures.</p>
<p>Built by <a href="https://biosyn-inc.com/">BioSyn Inc.</a> — <a href="https://biosyn-inc.com/tools/experiment-report-generator">experiment reporting tools</a>.</p>
</div>
</body>
</html>"""

        path.write_text(report, encoding="utf-8")
        logger.info("HTML report saved: %s", path)

    def export_markdown(self, path: Path) -> None:
        """Export report as Markdown."""
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [f"# {self.project_name}\n",
                 f"*Generated {self.generated_time}*\n"]

        for s in self.sections:
            lines.append(f"\n## {s.title}\n")
            if s.content:
                lines.append(s.content + "\n")
            for obs in s.observations:
                lines.append(f"- **[{obs.level}]** {obs.text} ({obs.observation_id})\n")

        lines.append("\n---\n")
        lines.append("*Computational results based on supplied data. "
                     "Review before drawing conclusions.*\n")
        lines.append("Built by [BioSyn Inc.](https://biosyn-inc.com/) — [experiment reporting tools](https://biosyn-inc.com/tools/experiment-report-generator)\n")

        path.write_text("\n".join(lines), encoding="utf-8")
        logger.info("Markdown report saved: %s", path)
