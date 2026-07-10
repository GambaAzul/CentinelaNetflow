from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when
from pyspark.ml.feature import VectorAssembler, StandardScaler
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml import Pipeline
from pyspark.ml.evaluation import BinaryClassificationEvaluator, MulticlassClassificationEvaluator

spark = SparkSession.builder.appName("CentinelaPipelineEntrenamiento").getOrCreate()

ruta = "Datos/PowerBI/FlujosRecientesCentinela.csv"
datos = spark.read.option("header", "true").option("sep", ";").option("inferSchema", "true").csv(ruta)
limpios = datos.dropna(subset=["puerto", "protocolo", "duracionms", "bytesentrada", "bytessalida", "paquetesentrada", "paquetessalida", "riesgo"])
base = limpios.withColumn("etiqueta", when(col("riesgo") >= 70, 1).otherwise(0))
columnas = ["puerto", "protocolo", "duracionms", "bytesentrada", "bytessalida", "paquetesentrada", "paquetessalida"]
ensamblador = VectorAssembler(inputCols=columnas, outputCol="variables")
escalador = StandardScaler(inputCol="variables", outputCol="variablesEscaladas")
modelo = RandomForestClassifier(featuresCol="variablesEscaladas", labelCol="etiqueta", numTrees=80, maxDepth=8, seed=42)
pipeline = Pipeline(stages=[ensamblador, escalador, modelo])
entrenamiento, prueba = base.randomSplit([0.8, 0.2], seed=42)
ajuste = pipeline.fit(entrenamiento)
predicciones = ajuste.transform(prueba)
auc = BinaryClassificationEvaluator(labelCol="etiqueta").evaluate(predicciones)
f1 = MulticlassClassificationEvaluator(labelCol="etiqueta", metricName="f1").evaluate(predicciones)
exactitud = MulticlassClassificationEvaluator(labelCol="etiqueta", metricName="accuracy").evaluate(predicciones)
print("AUC", round(auc, 4))
print("F1", round(f1, 4))
print("Exactitud", round(exactitud, 4))
ajuste.write().overwrite().save("Resultados/ModeloSparkCentinela")