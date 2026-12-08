"""Measure one redundant repartition on synthetic data in a local Spark session."""

from __future__ import annotations

import argparse
import io
import json
import platform
import re
from collections import Counter
from collections.abc import Hashable, Sequence
from contextlib import redirect_stdout
from statistics import median
from time import perf_counter
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pyspark.sql import DataFrame

KEYS = 64
PARTITIONS = 8


def positive_int(value: str) -> int:
    result = int(value)
    if result < 1:
        raise argparse.ArgumentTypeError("must be >= 1")
    return result


def same_output(
    left_schema: object, left: Sequence[Hashable], right_schema: object, right: Sequence[Hashable]
) -> bool:
    """Compare exact schemas and all output rows, counting duplicate rows."""
    return left_schema == right_schema and Counter(left) == Counter(right)


def exchange_count(frame: DataFrame) -> int:
    output = io.StringIO()
    with redirect_stdout(output):
        frame.explain()
    return len(re.findall(r"\bExchange\b", output.getvalue()))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=positive_int, default=1_000_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--repeats", type=positive_int, default=5)
    parser.add_argument("--warmups", type=positive_int, default=2)
    args = parser.parse_args()
    if args.repeats < 2:
        parser.error("--repeats must be at least 2")
    if not -(2**63) <= args.seed < 2**63:
        parser.error("--seed must fit in a signed 64-bit integer")

    try:
        from pyspark.sql import SparkSession
        from pyspark.sql import functions as F
    except ModuleNotFoundError as exc:
        if exc.name != "pyspark":
            raise
        parser.exit(2, "Install the benchmark dependency: python -m pip install pyspark==4.0.1\n")

    spark = (
        SparkSession.builder.master("local[2]")
        .appName("SparkOptimizer redundant repartition benchmark")
        .config("spark.ui.enabled", "false")
        .config("spark.ui.showConsoleProgress", "false")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.sql.adaptive.enabled", "false")
        .config("spark.sql.shuffle.partitions", PARTITIONS)
        .getOrCreate()
    )
    try:
        spark.sparkContext.setLogLevel("ERROR")

        def build_frame(*, baseline: bool) -> DataFrame:
            source = spark.range(0, args.rows, numPartitions=PARTITIONS).select(
                (F.col("id") % KEYS).alias("key"),
                F.pmod(
                    F.xxhash64(F.col("id") % 4096, F.lit(args.seed).cast("long")), F.lit(1000)
                ).alias("value"),
            )
            if baseline:
                source = source.repartition(PARTITIONS)
            return source.groupBy("key").agg(
                F.count(F.lit(1)).alias("rows"), F.sum("value").alias("total")
            )

        variants = ("baseline", "candidate")
        exchanges = {
            name: exchange_count(build_frame(baseline=name == "baseline")) for name in variants
        }
        if exchanges["baseline"] != exchanges["candidate"] + 1:
            parser.exit(1, f"Expected exactly one extra Exchange in the baseline: {exchanges}\n")

        samples: dict[str, list[float]] = {name: [] for name in variants}
        for index in range(args.warmups + args.repeats):
            order = variants if index % 2 == 0 else tuple(reversed(variants))
            outputs = {}
            elapsed = {}
            schemas = {}
            for name in order:
                # Build a fresh query so repeated collects cannot reuse completed shuffle work.
                frame = build_frame(baseline=name == "baseline")
                started = perf_counter()
                # groupBy has at most KEYS rows, so collect is bounded.
                outputs[name] = frame.collect()
                elapsed[name] = perf_counter() - started
                schemas[name] = frame.schema
            if not same_output(
                schemas["baseline"],
                outputs["baseline"],
                schemas["candidate"],
                outputs["candidate"],
            ):
                parser.exit(1, "Schema or output rows differ; no timings reported.\n")
            if index >= args.warmups:
                for name in variants:
                    samples[name].append(elapsed[name])

        report = {
            "spark_version": spark.version,
            "python_version": platform.python_version(),
            "master": spark.sparkContext.master,
            "rows": args.rows,
            "seed": args.seed,
            "shuffle_partitions": PARTITIONS,
            "adaptive_execution": False,
            "warmup_pairs": args.warmups,
            "measured_pairs": args.repeats,
            "exact_output_match": True,
            "plan_exchanges": exchanges,
            "samples_seconds": samples,
            "median_seconds": {name: median(values) for name, values in samples.items()},
        }
        print(json.dumps(report, indent=2))
    finally:
        spark.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
