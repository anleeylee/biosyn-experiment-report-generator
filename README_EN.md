# BioSyn Experiment Report Generator

> **Structured experiment report generator** — import data → QC → statistics → figures → reproducible reports with full provenance. AI is optional and anti-hallucination enforced.

## Overview

Lab data lives in spreadsheets, FASTA files, and notebooks. Writing a report means copy-pasting everything by hand. **BioSyn Experiment Report Generator** structures the entire workflow: import → clean → analyze → figure → report, with every step recorded for reproducibility.

> For online research tools, visit [BioSyn experiment report tools](https://biosyn-inc.com/tools/experiment-report-generator) — this is the desktop report-generation companion.

## Quick Start

```bash
git clone https://github.com/your-org/biosyn-experiment-report-generator.git
cd biosyn-experiment-report-generator
pip install -r requirements.txt

python -m src.main create ./my_experiment
python -m src.main import examples/sample_data.csv --project ./my_experiment
python -m src.main analyze --project ./my_experiment
```

## Anti-Hallucination

Every claim is tagged: **FACT / CALCULATION / OBSERVATION / INTERPRETATION / HYPOTHESIS**. AI conclusions must bind to dataset, column, row, figure, or calculation. AI is off by default.

## Report Sections

1. Experiment Overview
2. Input Data
3. Methods / Calculations
4. Data QC
5. Results
6. Tables
7. Figures
8. Interpretation Notes
9. Limitations
10. Appendix

## Privacy

Local-first. Raw data is never modified. AI is optional and off by default. If enabled, data transmission is explicitly acknowledged by the user.

## Keywords

`experiment report generator`, `lab report software`, `scientific reporting`, `research data management`, `provenance tracking`, `reproducible research`, `lab notebook`, `data analysis report`

## About

Built by [BioSyn Inc.](https://biosyn-inc.com/)

## License

[MIT](LICENSE)
