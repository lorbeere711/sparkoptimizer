import ast

from sparkoptimizer.core.models import Finding


def _segment(source: str, node: ast.AST) -> str:
    return ast.get_source_segment(source, node) or ast.unparse(node)


class DeltaOptimizeRule:
    rule_id = "DELTA-MAINTENANCE-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        found: list[Finding] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                text = node.value.lower()
                if "vacuum " in text or "optimize " in text:
                    code = _segment(source, node)
                    found.append(
                        Finding(
                            self.rule_id,
                            file,
                            node.lineno,
                            code,
                            "Delta maintenance SQL should be scheduled and reviewed rather than "
                            "run unnecessarily per pipeline execution.",
                            "medium",
                            0.72,
                            0.65,
                            "Run OPTIMIZE/VACUUM according to file-count and retention policy; "
                            "measure small-file risk first.",
                            (
                                "VACUUM affects time travel and may delete data within the "
                                "configured retention window.",
                            ),
                            code,
                            "-- Schedule maintenance separately; use ZORDER only for a proven "
                            "workload benefit",
                        )
                    )
        return found
