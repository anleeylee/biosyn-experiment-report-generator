"""Tests for BioSyn Experiment Report Generator."""
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from project import ExperimentProject, Dataset
from stats_engine import descriptive_stats, t_test_independent
from report import ReportGenerator, TaggedObservation


def test_project_create():
    with tempfile.TemporaryDirectory() as tmp:
        proj = ExperimentProject(Path(tmp) / "test_proj")
        proj.create()
        assert (proj.root / "raw").exists()
        assert (proj.root / "project.json").exists()


def test_project_save_load():
    with tempfile.TemporaryDirectory() as tmp:
        proj = ExperimentProject(Path(tmp) / "test_proj")
        proj.create()
        proj.datasets.append(Dataset(name="ds1", source_file="test.csv"))
        proj.save()
        proj2 = ExperimentProject(Path(tmp) / "test_proj")
        proj2.load()
        assert len(proj2.datasets) == 1
        assert proj2.datasets[0].name == "ds1"


def test_descriptive_stats():
    vals = [1.0, 2.0, 3.0, 4.0, 5.0]
    s = descriptive_stats(vals, "test")
    assert s.n == 5
    assert s.mean == 3.0
    assert s.std > 0


def test_t_test():
    g1 = [1.0, 2.0, 3.0, 4.0, 5.0]
    g2 = [3.0, 4.0, 5.0, 6.0, 7.0]
    result = t_test_independent(g1, g2)
    assert result.test_name == "t-test (independent)"


def test_report_export():
    with tempfile.TemporaryDirectory() as tmp:
        r = ReportGenerator("Test Report")
        s = r.add_section("Results", "Test content")
        s.observations.append(TaggedObservation(
            observation_id="O-001", level="FACT",
            text="Mean = 3.0", source="test.csv", metric="value",
        ))
        r.export_html(Path(tmp) / "report.html")
        assert (Path(tmp) / "report.html").exists()


if __name__ == "__main__":
    test_project_create(); test_project_save_load()
    test_descriptive_stats(); test_t_test(); test_report_export()
    print("All tests passed!")
