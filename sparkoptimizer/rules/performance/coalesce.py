import ast

from sparkoptimizer.core.models import Finding


def _segment(source: str, node: ast.AST) -> str:
    return ast.get_source_segment(source, node) or ast.unparse(node)


class CoalesceRule:
    rule_id = "PERF-COALESCE-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        found: list[Finding] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and ast.unparse(node.func).endswith(".coalesce"):
                code = _segment(source, node)
                found.append(
                    Finding(
                        self.rule_id,
                        file,
                        node.lineno,
                        code,
                        "coalesce() after transformations can reduce task count but may create "
                        "large partitions.",
                        "medium",
                        0.60,
                        0.55,
                        "Use coalesce only when the target partition count is justified by output "
                        "size; verify partition sizes.",
                        ("Too few partitions can reduce parallelism or cause OOM.",),
                        code,
                        "# Verify target partition size before changing coalesce(1)",
                    )
                )
        return found
