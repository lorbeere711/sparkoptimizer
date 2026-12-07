import ast
from typing import Protocol

from sparkoptimizer.core.models import Finding


class Rule(Protocol):
    rule_id: str

    def analyze(self, source: str, file: str, tree: ast.AST) -> list[Finding]: ...
