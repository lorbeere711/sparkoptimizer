import ast

from sparkoptimizer.core.models import Finding


def _segment(source: str, node: ast.AST) -> str:
    return ast.get_source_segment(source, node) or ast.unparse(node)


class CacheBeforeActionRule:
    rule_id = "PERF-CACHE-001"

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]:
        found: list[Finding] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = ast.unparse(node.func)
            if name.endswith(".cache") or name.endswith(".persist"):
                code = _segment(source, node)
                found.append(
                    Finding(
                        self.rule_id,
                        file,
                        node.lineno,
                        code,
                        "Caching is expensive and worthwhile only when the DataFrame is reused by "
                        "multiple actions.",
                        "medium",
                        0.70,
                        0.65,
                        "Keep cache/persist only for a reused DataFrame; call unpersist when it "
                        "is no longer needed.",
                        (
                            "Caching consumes cluster memory and can trigger eviction or "
                            "recomputation.",
                        ),
                        code,
                        "df = df.cache()  # only if reused by multiple actions\n# df.unpersist() "
                        "when no longer needed",
                    )
                )
        return found
