import ast

from sparkoptimizer.core.models import Finding


def _segment(source: str, node: ast.AST) -> str:
    return ast.get_source_segment(source, node) or ast.unparse(node)


class GlobalOrderRule:
    rule_id = "PERF-SORT-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        found: list[Finding] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = ast.unparse(node.func)
            if name.endswith(".orderBy"):
                code = _segment(source, node)
                found.append(
                    Finding(
                        self.rule_id,
                        file,
                        node.lineno,
                        code,
                        "A global orderBy requires a shuffle and is costly unless output ordering "
                        "is required.",
                        "high",
                        0.82,
                        0.80,
                        "Remove orderBy if order is not observable; otherwise "
                        "sortWithPartitions/partition-local sorting may help.",
                        (
                            "Removing ordering can change output or nondeterministic consumer "
                            "behavior.",
                        ),
                        code,
                        "# Remove orderBy if global ordering is not required",
                    )
                )
        return found
