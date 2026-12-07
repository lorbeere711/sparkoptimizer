from pathlib import Path

from sparkoptimizer.analyzers.python_ast import PythonASTAnalyzer
from sparkoptimizer.core.models import Finding
from sparkoptimizer.rules.cost.full_scan import CountBeforeFilterRule
from sparkoptimizer.rules.delta.maintenance import DeltaOptimizeRule
from sparkoptimizer.rules.performance.broadcast_join import BroadcastHintRule
from sparkoptimizer.rules.performance.cache import CacheBeforeActionRule
from sparkoptimizer.rules.performance.coalesce import CoalesceRule
from sparkoptimizer.rules.performance.collect import CollectRule
from sparkoptimizer.rules.performance.distinct import DistinctRule
from sparkoptimizer.rules.performance.global_sort import GlobalOrderRule
from sparkoptimizer.rules.performance.python_udf import PythonUDFRule
from sparkoptimizer.rules.performance.repartition import RepartitionRule

DEFAULT_RULES = (
    CollectRule(),
    PythonUDFRule(),
    CountBeforeFilterRule(),
    RepartitionRule(),
    CacheBeforeActionRule(),
    GlobalOrderRule(),
    BroadcastHintRule(),
    CoalesceRule(),
    DeltaOptimizeRule(),
    DistinctRule(),
)


def analyze(path: str | Path) -> "Report":
    findings = PythonASTAnalyzer(DEFAULT_RULES).analyze_path(Path(path))
    return Report(findings)


class Report:
    def __init__(self, findings: list[Finding]) -> None:
        self.findings = findings

    def show(self) -> None:
        if not self.findings:
            print("No optimization findings.")
            return
        for finding in self.findings:
            print(f"{finding.rule_id} [{finding.severity}] {finding.file}:{finding.line}")
            print(f"  {finding.description}")
            print(f"  Recommendation: {finding.recommendation}")

    def to_dict(self) -> dict[str, object]:
        return {
            "findings": [finding.to_dict() for finding in self.findings],
            "count": len(self.findings),
        }
