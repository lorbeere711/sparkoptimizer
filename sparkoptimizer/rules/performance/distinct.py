import ast

from sparkoptimizer.core.models import Finding


def _segment(source: str, node: ast.AST) -> str:
    return ast.get_source_segment(source, node) or ast.unparse(node)


class DistinctRule:
    rule_id = "PERF-DISTINCT-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        found: list[Finding] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and ast.unparse(node.func).endswith(".distinct"):
                code = _segment(source, node)
                found.append(
                    Finding(
                        self.rule_id,
                        file,
                        node.lineno,
                        code,
                        "distinct() requires a shuffle and may be removable if uniqueness is "
                        "already guaranteed.",
                        "medium",
                        0.68,
                        0.70,
                        "Remove distinct only after confirming uniqueness by key and preserving "
                        "NULL semantics.",
                        ("Removing a real de-duplication changes row cardinality.",),
                        code,
                        "# Use dropDuplicates(['key']) only if deduplication semantics are known",
                    )
                )
        return found
