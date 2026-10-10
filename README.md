# BioSyn Experiment Report Generator

> **结构化实验报告生成器** — 把实验数据、计算结果、QC、图表和笔记整合成可追溯、可复现的标准化报告，原始数据永不修改。
>
> A structured experiment report generator: import data → QC → statistics → figures → generate reproducible HTML / DOCX / PDF reports with full provenance. AI is optional and anti-hallucination enforced.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Offline](https://img.shields.io/badge/Privacy-Offline-First-orange.svg)](#privacy)

## 核心功能

| 功能 | 说明 |
|------|------|
| **项目结构** | `raw/`（只读）→ `processed/` → `figures/` → `notes/` → `reports/`，全流程 provenance |
| **多格式导入** | CSV / XLSX / TSV 数据，FASTA 序列，TXT / Markdown 笔记，PNG / JPG 图片 |
| **10 个标准报告章节** | Overview / Input Data / Methods / QC / Results / Tables / Figures / Notes / Limitations / Appendix |
| **自动统计摘要** | mean, median, SD, SEM, CV%, 95% CI；高级：t-test, ANOVA, correlation |
| **自动图表** | bar / line / scatter / box / histogram / heatmap，标题和轴标签自动生成 |
| **反幻觉机制** | 每条结论标注 FACT / CALCULATION / OBSERVATION / INTERPRETATION / HYPOTHESIS 五级 |
| **证据绑定** | AI 生成的关键结论必须绑定到 dataset / column / row / figure / calculation |
| **多格式导出** | HTML（本地归档）、Markdown、DOCX（可编辑）、PDF（最终版） |
| **版本管理** | report_001, report_002... 每次记录输入文件、软件版本、参数、时间戳 |
| **AI 可选模块** | AI 默认关闭；启用时明确告知数据将发送给第三方 provider |

## 解决的痛点

实验做完了，数据散落在 Excel、FASTA 文件和笔记本里，写报告要手动复制粘贴数据和图表。BioSyn Experiment Report Generator 把整个流程结构化：导入数据 → 自动统计和出图 → 一键生成带 provenance 的报告。

> 在线实验工具请访问 [BioSyn 实验报告与科研工具](https://biosyn-inc.com/tools/experiment-report-generator) — 本工具是其桌面端实验报告增强版。

## 快速开始

## 依赖与安装

### 环境要求

- **Python 3.10+**

### 依赖包

| 包 | 用途 | 是否必需 |
|------|------|----------|
| `numpy` | 描述性统计、相关系数计算 | 必需 |
| `matplotlib` | 自动生成图表（柱状图、直方图、箱线图） | 必需 |
| `scipy` | 精确统计检验（MVP 使用标准库近似） | 可选 |
| `python-docx` | DOCX 报告导出（计划中） | 可选 |
| `reportlab` | PDF 报告导出（计划中） | 可选 |

> 项目管理、provenance 追踪、HTML/Markdown 报告生成**仅依赖 Python 标准库**。

### 安装指令

```bash
# 1. 克隆仓库
git clone https://github.com/your-org/biosyn-experiment-report-generator.git
cd biosyn-experiment-report-generator

# 2. 安装依赖
pip install -r requirements.txt

# 3. 创建项目
python -m src.main create ./my_experiment

# 4. 导入数据
python -m src.main import examples/sample_data.csv --project ./my_experiment

# 5. 分析并生成报告
python -m src.main analyze --project ./my_experiment
```

## 项目结构

```
my_experiment/
├── raw/           # 原始数据（只读，永不修改）
├── processed/     # 中间处理结果
├── figures/       # 自动生成的图表
├── notes/         # 你的实验笔记
├── reports/       # 生成的报告
└── project.json   # 项目元数据 + provenance
```

## 反幻觉五级标记

| 级别 | 含义 |
|------|------|
| **FACT** | 直接来自数据的事实 |
| **CALCULATION** | 由公式计算得出 |
| **OBSERVATION** | 从数据中观察到的模式 |
| **INTERPRETATION** | 对观察结果的解释 |
| **HYPOTHESIS** | 推测，需要进一步验证 |

## 科学边界

> Computational results are based on the supplied datasets and configured analytical parameters. They should be reviewed by the researcher and interpreted in the context of the experimental design and applicable laboratory procedures.

AI 功能默认关闭。核心分析不依赖 AI。AI 不得：创造数据、改写原始数据、删除异常数据而不记录、创造统计显著性、创造文献引用。

## Keywords

`experiment report generator`, `lab report software`, `scientific reporting`, `research data management`, `provenance tracking`, `reproducible research`, `lab notebook`, `data analysis report`, `anti-hallucination AI`

## About

By [BioSyn Inc.](https://biosyn-inc.com/) — explore more [experiment reporting and analysis tools](https://biosyn-inc.com/tools/experiment-report-generator).

## License

[MIT](LICENSE)
