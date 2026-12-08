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

## Reproduce the local Spark benchmark

From the repository root, with Java 21 and Python 3.11 or 3.12:

```bash
python -m pip install pyspark==4.0.1
python benchmarks/redundant_repartition.py --rows 1000000 --seed 42 --repeats 5
```

This example compares the same keyed aggregation with and without a redundant
`repartition(8)` on synthetic data. It requires the physical plan to show the
extra exchange and checks that every pair returns the exact same schema and
row multiset (including duplicates). Two warm-up pairs are excluded by default.
Run order alternates; the JSON report includes each measured time and the
median for each variant. Both use `local[2]` with adaptive execution disabled.

These are local wall-clock measurements, not cluster or cost estimates. The
`sparkoptimizer benchmark <pipeline>` CLI still does not run arbitrary code.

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
