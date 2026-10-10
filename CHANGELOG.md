# Changelog

## [1.0.0] - 2024-01-01
### Added
- Project structure: raw/ (read-only), processed/, figures/, notes/, reports/, project.json
- Data import: CSV, XLSX, TSV with provenance tracking
- 10 standard report sections (toggleable)
- Descriptive statistics: mean, median, SD, SEM, CV%, 95% CI
- Inferential stats: t-test, one-way ANOVA, Pearson correlation
- Auto figures: bar, histogram, box plot (matplotlib, non-interactive)
- Anti-hallucination: 5-level tagging (FACT / CALCULATION / OBSERVATION / INTERPRETATION / HYPOTHESIS)
- Evidence binding: observations reference dataset, column, metric
- Export: HTML, Markdown (DOCX / PDF planned)
- Versioned reports: report_001, report_002... with provenance log
- AI as optional module (disabled by default)
- Local-first: raw data never modified, never uploaded
- Full CLI: create, import, analyze, export
