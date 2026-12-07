import ast
from textwrap import dedent

from sparkoptimizer import DEFAULT_RULES
from sparkoptimizer.analyzers.python_ast import PythonASTAnalyzer


def test_collect_is_detected():
    source = dedent('''
        rows = df.collect()
    ''')
    tree = ast.parse(source)
    findings = []
    from sparkoptimizer.rules.performance.collect import CollectRule
    findings = CollectRule().analyze(source, "example.py", tree)
    assert any(f.rule_id == "PERF-COLLECT-001" for f in findings)


def test_analyze_directory(tmp_path):
    (tmp_path / "pipeline.py").write_text("df = df.repartition(100)\n", encoding="utf-8")
    report = PythonASTAnalyzer(DEFAULT_RULES).analyze_path(tmp_path)
    assert any(f.rule_id == "PERF-REPARTITION-001" for f in report)


def test_collect_report_is_json_serializable():
    import tempfile
    from pathlib import Path

    from sparkoptimizer import analyze
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "pipeline.py"
        path.write_text("rows = df.collect()\n", encoding="utf-8")
        report = analyze(path)
        assert report.to_dict()["count"] == 1
