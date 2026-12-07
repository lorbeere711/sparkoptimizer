
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (SparkSession.builder.master("local[2]").appName("sparkoptimizer-example").getOrCreate())

df = spark.range(1_000_000)
wide = df.repartition(100)
wide = wide.withColumn("value", F.udf(lambda x: str(x))("id"))
rows = wide.collect()
