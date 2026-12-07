import ast

from sparkoptimizer.core.models import Finding


def _segment(source: str, node: ast.AST) -> str:
    return ast.get_source_segment(source, node) or ast.unparse(node)


class RepartitionRule:
    rule_id = "PERF-REPARTITION-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        found: list[Finding] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = ast.unparse(node.func)
            if name.endswith(".repartition"):
                code = _segment(source, node)
                found.append(
                    Finding(
                        self.rule_id,
                        file,
                        node.lineno,
                        code,
                        "An explicit repartition introduces a shuffle and should only be used for "
                        "a justified output or partition target.",
                        "medium",
                        0.82,
                        0.70,
                        "Remove it if no downstream action or subsequent join/write requires that "
                        "partitioning.",
                        (
                            "Removing partitioning can change parallelism or downstream "
                            "distribution.",
                        ),
                        code,
                        "# Prefer coalesce for reducing partitions, or remove the repartition if "
                        "unnecessary",
                    )
                )
        return found
