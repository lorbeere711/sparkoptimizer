import ast

from sparkoptimizer.core.models import Finding


def _text(node: ast.AST) -> str:
    try:
        return ast.get_source_segment(_source, node) or ast.unparse(node)
    except Exception:
        return ast.unparse(node)


_source = ""


class CollectRule:
    rule_id = "PERF-COLLECT-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        global _source
        _source = source
        return [
            Finding(
                self.rule_id,
                file,
                node.lineno,
                _text(node),
                "collect() moves a potentially large distributed result to the driver.",
                "high",
                0.92,
                0.85,
                "Avoid collect(); use distributed filtering/aggregation or toLocalIterator only "
                "for bounded data.",
                ("An incorrect rewrite can change driver memory behavior or reduce scalability.",),
                _text(node),
                "# Keep distributed; aggregate or write results "
                "instead:\nresult.write.mode('overwrite').parquet('/safe/output')",
            )
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "collect"
        ]
