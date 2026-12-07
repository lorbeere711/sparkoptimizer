from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Finding:
    rule_id: str
    file: str
    line: int
    detected_code: str
    description: str
    severity: str
    confidence: float
    performance_impact: float
    recommendation: str
    risks: tuple[str, ...]
    original_code: str
    optimized_example: str

    def to_dict(self) -> dict[str, object]:
        return {
            "rule_id": self.rule_id,
            "file": self.file,
            "line": self.line,
            "detected_code": self.detected_code,
            "description": self.description,
            "severity": self.severity,
            "confidence": self.confidence,
            "performance_impact": self.performance_impact,
            "estimated_savings": None,
            "recommendation": self.recommendation,
            "risks": list(self.risks),
            "original_code": self.original_code,
            "optimized_example": self.optimized_example,
        }
