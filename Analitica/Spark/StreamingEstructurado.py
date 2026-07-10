from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType
from pyspark.sql.functions import col
from IPython.display import clear_output
import time

spark = SparkSession.builder.appName("CentinelaStreamingEstructurado").getOrCreate()

esquema = StructType([
    StructField("evento", StringType(), True),
    StructField("cantidad", IntegerType(), True)
])

flujo = spark.readStream.schema(esquema).option("header", "true").csv("/content/errors_logs/")
filtrado = flujo.filter(col("evento") == "error")
conteo = filtrado.groupBy("evento").count()

consulta = conteo.writeStream.format("memory").queryName("erroresenvivo").outputMode("complete").start()

for intento in range(30):
    clear_output(wait=True)
    spark.sql("select * from erroresenvivo order by count desc").show(truncate=False)
    time.sleep(2)

consulta.stop()