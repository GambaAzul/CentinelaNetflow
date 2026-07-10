library(DBI)
library(RPostgres)
library(ggplot2)

conexion <- dbConnect(RPostgres::Postgres(), dbname="centinela", host="localhost", port=5432, user="centinela", password="centinela")
datos <- dbGetQuery(conexion, "select puerto, categoria, riesgo, bytesentrada, bytessalida from flujos limit 20000")
grafico <- ggplot(datos, aes(x=factor(puerto), y=riesgo)) + geom_boxplot() + labs(title="Distribución de riesgo por puerto", x="Puerto", y="Riesgo")
ggsave("Resultados/BoxplotRiesgoPuertos.png", grafico, width=10, height=5)
dbDisconnect(conexion)