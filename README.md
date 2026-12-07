# SparkOptimizer

[![CI](https://github.com/lorbeere711/sparkoptimizer/actions/workflows/ci.yml/badge.svg)](https://github.com/lorbeere711/sparkoptimizer/actions)

SparkOptimizer is a small, explainable static analysis library for finding potentially costly PySpark patterns before deployment.

## Installation

```bash
python -m pip install -e ".[dev]"
```

## Quick start

```python
import sparkoptimizer as so

report = so.analyze("./pipelines")
report.show()
```

## CLI

```bash
sparkoptimizer scan ./pipelines
sparkoptimizer scan ./pipelines --format json
sparkoptimizer explain ./execution-plan.txt
sparkoptimizer benchmark ./pipeline.py
```

## Confidence and impact

The scores are heuristic values defined by each rule, not measured savings:

- **confidence** describes certainty that the identified pattern matches the rule.
- **performance_impact** describes the expected upper-bound concern if the pattern is harmful.
- The MVP has no estimated or measured cost savings.

Catalyst and Adaptive Query Execution may already handle many transformations. Static findings should therefore be reviewed rather than applied automatically.

## Safety

SparkOptimizer does not modify source code in the MVP. Broadcast hints, repartition changes, UDF rewrites, caching changes, and sort removal require manual review and semantic validation.

## Limitations

- Python AST analysis does not infer DataFrame sizes or runtime state.
- Spark execution plans and Databricks runtime metrics are not yet ingested.
- The MVP does not claim measurable cost savings.
- Auto-fixes are intentionally not implemented.

## Roadmap

See [ROADMAP.md](ROADMAP.md).
