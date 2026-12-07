import ast

from sparkoptimizer.core.models import Finding


def _segment(source: str, node: ast.AST) -> str:
    return ast.get_source_segment(source, node) or ast.unparse(node)


class PythonUDFRule:
    rule_id = "PERF-UDF-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        found: list[Finding] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = ast.unparse(node.func)
            if name in {"udf", "pyspark.sql.functions.udf"}:
                code = _segment(source, node)
                found.append(
                    Finding(
                        self.rule_id,
                        file,
                        node.lineno,
                        code,
                        "Python UDFs may deserialize rows and add Python/JVM serialization "
                        "overhead.",
                        "medium",
                        0.88,
                        0.75,
                        "Prefer pyspark.sql.functions built-ins or use SQL expressions when "
                        "equivalent.",
                        (
                            "No native equivalent exists for some business-specific logic.",
                            "Preserve NULL and type semantics.",
                        ),
                        code,
                        "from pyspark.sql import functions as F\n# Example: F.upper(col) instead "
                        "of a Python UDF",
                    )
                )
        return found
