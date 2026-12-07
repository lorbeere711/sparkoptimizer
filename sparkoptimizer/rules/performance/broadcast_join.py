import ast

from sparkoptimizer.core.models import Finding


def _segment(source: str, node: ast.AST) -> str:
    return ast.get_source_segment(source, node) or ast.unparse(node)


class BroadcastHintRule:
    rule_id = "PERF-JOIN-BROADCAST-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        found: list[Finding] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = ast.unparse(node.func)
            if name.endswith(".join"):
                code = _segment(source, node)
                found.append(
                    Finding(
                        self.rule_id,
                        file,
                        node.lineno,
                        code,
                        "A join may benefit from a broadcast hint if one side is small, but size "
                        "is unknown statically.",
                        "low",
                        0.45,
                        0.55,
                        "Measure sides and use F.broadcast(small_df) only when it fits safely in "
                        "executor memory.",
                        (
                            "Broadcast can cause OOM if the table grows or statistics are "
                            "misleading.",
                            "Duplicate and NULL join semantics must remain unchanged.",
                        ),
                        code,
                        "joined = large_df.join(F.broadcast(small_df), 'id', 'left')",
                    )
                )
        return found
