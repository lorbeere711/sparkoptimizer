import ast
from pathlib import Path

from sparkoptimizer.core.models import Finding
from sparkoptimizer.core.rules import Rule


class PythonASTAnalyzer:
    def __init__(self, rules: tuple[Rule, ...]) -> None:
        self.rules = rules

    def analyze_file(self, path: Path) -> list[Finding]:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        findings: list[Finding] = []
        for rule in self.rules:
            findings.extend(rule.analyze(source, str(path), tree))
        return sorted(findings, key=lambda item: (item.file, item.line, item.rule_id))

    def analyze_path(self, path: Path) -> list[Finding]:
        if path.is_file():
            return self.analyze_file(path) if path.suffix == ".py" else []
        findings: list[Finding] = []
        if path.is_dir():
            for child in sorted(path.rglob("*.py")):
                findings.extend(self.analyze_file(child))
        return findings
