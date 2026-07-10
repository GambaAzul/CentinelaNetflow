Sistema de analítica Big Data para flujos NetFlow con API FastAPI, PostgreSQL, Prometheus, Grafana, exportaciones CSV para Power BI, scripts Spark, scripts R y documentación técnica para exposición final.

Instrucciones:

1. Abrir Docker Desktop.
2. Entrar a la carpeta del proyecto.
3. Ejecutar "ArrancarProyecto.bat".
4. Abrir "http://localhost:8000".

Arranque por terminal

docker compose down --remove-orphans
docker compose up -d --build
docker compose ps

URLs:

- Panel principal: "http://localhost:8000"
- Salud API: "http://localhost:8000/salud"
- API documentada: "http://localhost:8000/docs"
- Métricas Prometheus: "http://localhost:8000/metricas"
- Prometheus: "http://localhost:9090"
- Grafana: "http://localhost:3000"

Evidencias para la rúbrica

- Arquitectura Big Data: "compose.yml", "BaseDatos", "Documentacion/Arquitectura.svg".
- PostgreSQL y ELT: "BaseDatos/Inicio".
- Spark y streaming: "Analitica/Spark".
- Machine Learning y MLOps: "ServicioApi/Analisis.py", "Analitica/Spark/PipelineEntrenamiento.py", panel MLOps.
- Power BI, DAX y Power Query: "PowerBI" y "Datos/PowerBI".
- Calidad, seguridad y normas: "Documentacion/SeguridadWeb.md", "Documentacion/SeguridadPublicacionAplus.md", panel de normas.
- Datos tangibles exportables: botón "Exportar paquete CSV" y carpeta "Datos/PowerBI".


Diagnóstico

Si por alguna extraña razón aparece "ERR_CONNECTION_REFUSED", ejecutar:

docker compose ps
docker compose logs --tail=120 centinelanetflowapi

También por si las dudas "VerificarProyecto.bat" y "VerLogsApi.bat".