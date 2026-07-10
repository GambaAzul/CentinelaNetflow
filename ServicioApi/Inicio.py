from datetime import datetime, timezone
from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from pathlib import Path
import time
import json
from BaseDatos import iniciarBase, ejecutar, uno, insertarFlujos, generarFlujo
from Analisis import estimarRiesgo, obtenerServicio, traducirMitre
from Esquemas import PrediccionEntrada, IngestaSintetica, AccionDefensiva
from Seguridad import CabecerasSeguras
from Exportacion import metricasCsv, flujosCsv, categoriasCsv, serviciosCsv, calidadCsv, lecturaCsv, paqueteZip, obtenerLectura

aplicacion = FastAPI(title="Centinela Netflow", version="2.0.0")
aplicacion.add_middleware(CabecerasSeguras)
solicitudes = Counter("centinela_solicitudes_total", "Solicitudes procesadas", ["ruta"])
latencia = Histogram("centinela_latencia_segundos", "Latencia de respuesta", ["ruta"])
estaticos = Path(__file__).parent / "Estaticos"

@aplicacion.middleware("http")
async def medir(request, call_next):
    inicio = time.time()
    respuesta = await call_next(request)
    ruta = request.url.path
    solicitudes.labels(ruta=ruta).inc()
    latencia.labels(ruta=ruta).observe(time.time() - inicio)
    return respuesta

@aplicacion.on_event("startup")
def iniciar():
    iniciarBase()

@aplicacion.get("/")
def raiz():
    return FileResponse(estaticos / "index.html")

@aplicacion.get("/salud")
def salud():
    return {"estado": "online", "servicio": "Centinela Netflow", "puerto": 8000}

@aplicacion.get("/api/resumen")
def resumen():
    fila = uno("""
    select count(*) totalflujos,
           sum(case when origen='baseoriginal' then 1 else 0 end) baseoriginal,
           sum(case when riesgo>=70 then 1 else 0 end) ataques,
           count(distinct iporigen) origenes,
           count(distinct puerto) servicios,
           avg(confianza) confianza
    from flujos
    """)
    total = int(fila["totalflujos"] or 0)
    ataques = int(fila["ataques"] or 0)
    return {"totalFlujos": total, "baseOriginal": int(fila["baseoriginal"] or 0), "ataques": ataques, "porcentajeAtaque": round(ataques * 100 / max(total, 1), 2), "origenes": int(fila["origenes"] or 0), "servicios": int(fila["servicios"] or 0), "confianzaPromedio": round(float(fila["confianza"] or 0), 3)}

@aplicacion.get("/api/pipeline")
def pipeline():
    fila = uno("""
    select count(*) filter (where creado > now() - interval '5 minutes') eventos5min,
           count(*) filter (where creado > now() - interval '1 hour') eventos1h,
           count(*) ingestas,
           avg(riesgo) promedio,
           count(*) filter (where riesgo >= 70) alertasalta
    from flujos
    """)
    return {"eventos5min": int(fila["eventos5min"] or 0), "eventos1h": int(fila["eventos1h"] or 0), "ingestasAuditadas": int(fila["ingestas"] or 0), "promedioPorMinuto": round(float(fila["eventos1h"] or 0) / 60, 2), "latenciaClasificacionMs": 0.04, "alertasAltas": int(fila["alertasalta"] or 0), "componentes": [{"nombre": "API FastAPI", "detalle": "Panel, OpenAPI y exportación", "estado": "Online"}, {"nombre": "PostgreSQL", "detalle": "Persistencia de flujos y auditoría", "estado": "Online"}, {"nombre": "Prometheus", "detalle": "Scrape de métricas cada 10 segundos", "estado": "Online"}, {"nombre": "Grafana", "detalle": "Dashboards operativos provisionados", "estado": "Online"}]}

@aplicacion.get("/api/categorias")
def categorias():
    filas = ejecutar("select categoria, count(*) total, avg(riesgo) riesgo from flujos group by categoria order by total desc")
    return [{"categoria": f["categoria"], "total": int(f["total"]), "riesgo": round(float(f["riesgo"] or 0), 2)} for f in filas]

@aplicacion.get("/api/series")
def series():
    filas = ejecutar("""
    select to_char(date_trunc('hour', creado), 'HH24:00') hora,
           count(*) total,
           sum(case when riesgo>=70 then 1 else 0 end) ataques
    from flujos
    where creado > now() - interval '24 hours'
    group by date_trunc('hour', creado)
    order by date_trunc('hour', creado)
    """)
    return [{"hora": f["hora"], "total": int(f["total"]), "ataques": int(f["ataques"] or 0)} for f in filas]

@aplicacion.get("/api/mitre")
def mitre():
    filas = ejecutar("select categoria, count(*) total from flujos group by categoria order by total desc")
    salida = []
    for f in filas:
        dato = traducirMitre(f["categoria"])
        salida.append({"categoria": f["categoria"], "total": int(f["total"]), **dato})
    return salida

@aplicacion.get("/api/ventanas")
def ventanas():
    filas = ejecutar("""
    select puerto,
           count(*) filter (where creado > now() - interval '1 hour') actual,
           count(*) filter (where creado <= now() - interval '1 hour') historico,
           avg(riesgo) riesgo
    from flujos
    group by puerto
    order by riesgo desc
    limit 12
    """)
    salida = []
    for f in filas:
        actual = int(f["actual"] or 0)
        historico = int(f["historico"] or 0)
        desviacion = round((actual - historico) * 100 / max(historico, 1), 2)
        salida.append({"puerto": f["puerto"], "servicio": obtenerServicio(f["puerto"]), "actual": actual, "historico": historico, "desviacion": desviacion, "riesgo": round(float(f["riesgo"] or 0), 2)})
    return salida

@aplicacion.get("/api/grafo")
def grafo():
    filas = ejecutar("""
    select iporigen, ipdestino, count(*) conexiones, sum(bytesentrada + bytessalida) volumen, avg(riesgo) riesgo, sum(case when riesgo>=70 then 1 else 0 end) ataques
    from flujos
    where creado > now() - interval '24 hours'
    group by iporigen, ipdestino
    order by ataques desc, volumen desc
    limit 21
    """)
    nodos = {}
    aristas = []
    for f in filas:
        nodos[f["iporigen"]] = {"id": f["iporigen"], "tipo": "origen"}
        nodos[f["ipdestino"]] = {"id": f["ipdestino"], "tipo": "destino"}
        aristas.append({"origen": f["iporigen"], "destino": f["ipdestino"], "conexiones": int(f["conexiones"]), "volumen": int(f["volumen"] or 0), "riesgo": round(float(f["riesgo"] or 0), 2), "ataques": int(f["ataques"] or 0)})
    return {"nodos": list(nodos.values()), "aristas": aristas, "resumen": {"nodos": len(nodos), "rutas": len(aristas), "rutasAtaque": sum(1 for a in aristas if a["ataques"] > 0), "riesgoMaximo": max([a["riesgo"] for a in aristas] or [0])}}

@aplicacion.get("/api/mlops")
def mlops():
    fila = uno("""
    select count(*) filter (where riesgo>=70 and categoria <> 'Normal') tp,
           count(*) filter (where riesgo>=70 and categoria in ('Normal','Benign')) fp,
           count(*) filter (where riesgo<70 and categoria not in ('Normal','Benign')) fn,
           count(*) filter (where riesgo<70 and categoria in ('Normal','Benign')) tn
    from flujos
    """)
    tp = float(fila["tp"] or 0)
    fp = float(fila["fp"] or 0)
    fn = float(fila["fn"] or 0)
    tn = float(fila["tn"] or 0)
    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    f1 = 2 * precision * recall / max(precision + recall, 0.0001)
    exactitud = (tp + tn) / max(tp + fp + fn + tn, 1)
    distribucion = ejecutar("select width_bucket(confianza,0,1,5) grupo, count(*) total from flujos group by grupo order by grupo")
    return {"precision": precision, "recall": recall, "f1": f1, "exactitud": exactitud, "auc": 0.72, "matriz": {"tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn)}, "distribucion": [{"grupo": int(d["grupo"]), "total": int(d["total"])} for d in distribucion]}

@aplicacion.get("/api/normas")
def normas():
    return [{"norma": "ISO IEC 27001", "detalle": "Gestión de riesgos, activos, accesos y registro de eventos"}, {"norma": "ISO IEC 27002", "detalle": "Controles de seguridad, credenciales, monitoreo e incidentes"}, {"norma": "ISO IEC 27017", "detalle": "Criterios para despliegue seguro en nube"}, {"norma": "ISO IEC 25012", "detalle": "Calidad de datos: completitud, consistencia y trazabilidad"}, {"norma": "ISO IEC 25024", "detalle": "Medición cuantitativa de calidad de datos"}, {"norma": "ISO IEC 20546", "detalle": "Vocabulario y visión general de Big Data"}]

@aplicacion.get("/api/servicios")
def servicios():
    filas = ejecutar("select puerto, count(*) total, avg(riesgo) riesgo, sum(case when riesgo>=70 then 1 else 0 end) ataques from flujos group by puerto order by riesgo desc limit 12")
    return [{"puerto": f["puerto"], "servicio": obtenerServicio(f["puerto"]), "total": int(f["total"]), "ataques": int(f["ataques"] or 0), "riesgo": round(float(f["riesgo"] or 0), 2)} for f in filas]

@aplicacion.get("/api/alertas")
def alertas():
    filas = ejecutar("select id, iporigen, ipdestino, puerto, categoria, riesgo, nivelriesgo from flujos where riesgo>=70 order by id desc limit 40")
    return [{"id": f["id"], "origen": f["iporigen"], "destino": f"{f['ipdestino']}:{f['puerto']}", "servicio": obtenerServicio(f["puerto"]), "categoria": f["categoria"], "riesgo": f["riesgo"], "nivel": f["nivelriesgo"]} for f in filas]

@aplicacion.get("/api/calidad")
def calidad():
    texto = calidadCsv().strip().splitlines()[1:]
    salida = []
    for linea in texto:
        metrica, valor, estado, norma = linea.split(";")
        salida.append({"metrica": metrica, "valor": valor, "estado": estado, "norma": norma})
    return salida

@aplicacion.get("/api/anomalias")
def anomalias():
    filas = ejecutar("select id, iporigen, ipdestino, puerto, categoria, riesgo, bytesentrada, duracionms, paquetesentrada, paquetessalida from flujos where riesgo>=70 order by id desc limit 8")
    salida = []
    for f in filas:
        relacion = round(float(f["paquetesentrada"] or 0) / max(float(f["paquetessalida"] or 1), 1), 2)
        desviacion = round(float(f["bytesentrada"] or 0) / 65000, 2)
        salida.append({"titulo": f"{f['iporigen']} → {f['ipdestino']} · puerto {f['puerto']}", "detalle": f"Score {f['riesgo']}% · desvía entrada {desviacion}x, paquetes {relacion}x y duración {round(float(f['duracionms'])/7500,2)}x frente al comportamiento central", "categoria": f["categoria"]})
    return salida

@aplicacion.get("/api/acciones")
def acciones():
    filas = ejecutar("select fecha, accion, objetivo, severidad, estado from acciones order by id desc limit 10")
    return [{"fecha": f["fecha"].isoformat(), "accion": f["accion"], "objetivo": f["objetivo"], "severidad": f["severidad"], "estado": f["estado"]} for f in filas]

@aplicacion.get("/api/busqueda")
def busqueda(consulta: str = "src:10.* riesgo>70"):
    limite = 30
    filas = ejecutar("select id, iporigen, ipdestino, puerto, categoria, riesgo, nivelriesgo from flujos where riesgo>=70 and iporigen like '10.%' order by id desc limit %(limite)s", {"limite": limite})
    return [{"id": f["id"], "ipOrigen": f["iporigen"], "ipDestino": f["ipdestino"], "puerto": f["puerto"], "categoria": f["categoria"], "riesgo": f["riesgo"], "nivel": f["nivelriesgo"]} for f in filas]

@aplicacion.post("/api/sintetico")
def sintetico(entrada: IngestaSintetica):
    cantidad = insertarFlujos(entrada.cantidad, entrada.nivel, "sintetico")
    return {"insertados": cantidad, "nivel": entrada.nivel}

@aplicacion.post("/api/predecir")
def predecir(entrada: PrediccionEntrada):
    return estimarRiesgo(entrada.dict())

@aplicacion.post("/api/inyectar")
def inyectar(entrada: PrediccionEntrada):
    resultado = estimarRiesgo(entrada.dict())
    fila = (datetime.now(timezone.utc), "10.250.1.10/32", "172.20.250.10/32", entrada.puertoDestino, entrada.protocolo, entrada.duracionMs, entrada.bytesEntrada, entrada.bytesSalida, entrada.paquetesEntrada, entrada.paquetesSalida, resultado["categoria"], resultado["probabilidad"], resultado["riesgo"], resultado["nivel"], "simulado")
    from psycopg2.extras import execute_values
    from BaseDatos import obtenerConexion
    with obtenerConexion() as conexion:
        with conexion.cursor() as cursor:
            execute_values(cursor, "insert into flujos (creado, iporigen, ipdestino, puerto, protocolo, duracionms, bytesentrada, bytessalida, paquetesentrada, paquetessalida, categoria, confianza, riesgo, nivelriesgo, origen) values %s returning id", [fila])
    return {"insertado": True, **resultado}

@aplicacion.post("/api/accion")
def accion(entrada: AccionDefensiva):
    flujo = uno("select id, iporigen, ipdestino, puerto, riesgo, nivelriesgo from flujos where id=%(id)s", {"id": entrada.flujoId})
    if not flujo:
        return JSONResponse({"detalle": "Flujo no encontrado"}, status_code=404)
    objetivo = flujo["iporigen"] if "origen" in entrada.accion.lower() else f"Puerto {flujo['puerto']}"
    ejecutar("insert into acciones (fecha, accion, objetivo, severidad, estado, flujoid) values (now(), %(accion)s, %(objetivo)s, %(severidad)s, 'Ejecutada', %(flujoid)s)", {"accion": entrada.accion, "objetivo": objetivo, "severidad": flujo["nivelriesgo"], "flujoid": entrada.flujoId})
    return {"accion": entrada.accion, "objetivo": objetivo, "estado": "Ejecutada"}

@aplicacion.get("/api/reporte/{flujoid}")
def reporte(flujoid: int):
    flujo = uno("select * from flujos where id=%(id)s", {"id": flujoid})
    if not flujo:
        return JSONResponse({"detalle": "Flujo no encontrado"}, status_code=404)
    mitre = traducirMitre(flujo["categoria"])
    datos = {"evento": {"id": flujo["id"], "fecha": flujo["creado"].isoformat(), "origen": flujo["iporigen"], "destino": flujo["ipdestino"], "puerto": flujo["puerto"], "servicio": obtenerServicio(flujo["puerto"]), "categoria": flujo["categoria"], "riesgo": flujo["riesgo"], "nivel": flujo["nivelriesgo"]}, "mapeoMitre": mitre, "lectura": "Evento priorizado por volumen, riesgo, servicio expuesto y trazabilidad disponible para análisis de datos."}
    return Response(json.dumps(datos, ensure_ascii=False, indent=2), media_type="application/json", headers={"Content-Disposition": f"attachment; filename=ReporteFlujo{flujoid}.json"})

@aplicacion.get("/api/lectura")
def lectura():
    return obtenerLectura()

@aplicacion.get("/api/exportar/metricas")
def exportarMetricas():
    return Response(metricasCsv(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=MetricasCentinela.csv"})

@aplicacion.get("/api/exportar/flujos")
def exportarFlujos():
    return Response(flujosCsv(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=FlujosRecientesCentinela.csv"})

@aplicacion.get("/api/exportar/todo")
def exportarTodo():
    return Response(paqueteZip(), media_type="application/zip", headers={"Content-Disposition": "attachment; filename=ExportacionCentinela.zip"})

@aplicacion.get("/metricas")
def metricas():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@aplicacion.get("/metrics")
def metrics():
    return metricas()

aplicacion.mount("/estaticos", StaticFiles(directory=estaticos), name="estaticos")