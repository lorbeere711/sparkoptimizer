import ast

from sparkoptimizer.core.models import Finding


def _segment(source: str, node: ast.AST) -> str:
    return ast.get_source_segment(source, node) or ast.unparse(node)


class CountBeforeFilterRule:
    rule_id = "PERF-FILTER-ORDER-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        found: list[Finding] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and ast.unparse(node.func).endswith(".count"):
                code = _segment(source, node)
                found.append(
                    Finding(
                        self.rule_id,
                        file,
                        node.lineno,
                        code,
                        "A count action immediately following an unbounded DataFrame may indicate "
                        "a full-table scan.",
                        "medium",
                        0.55,
                        0.60,
                        "Apply selective filters and projection before count(); verify that "
                        "filters are pushed down.",
                        (
                            "Runtime metrics are required to confirm that an expensive full scan "
                            "occurs.",
                        ),
                        code,
                        "filtered = df.filter(F.col('event_date') >= '2025-01-01')\ncount = "
                        "filtered.count()",
                    )
                )
        return found
