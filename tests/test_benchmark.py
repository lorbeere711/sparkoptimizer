from benchmarks.redundant_repartition import same_output


def test_benchmark_output_comparison_counts_duplicates() -> None:
    schema = ("key:int", "rows:int")
    baseline = [(1, 2), (1, 2), (2, 1)]

    assert same_output(schema, baseline, schema, [(2, 1), (1, 2), (1, 2)])
    assert not same_output(schema, baseline, schema, [(1, 2), (2, 1), (2, 1)])
    assert not same_output(schema, baseline, ("key:long", "rows:int"), baseline)
