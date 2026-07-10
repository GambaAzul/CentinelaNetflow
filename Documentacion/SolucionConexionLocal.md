Si en caso el navegador muestra "ERR_CONNECTION_REFUSED" en "http://localhost:8000", el problema no es la interfaz ni la política CSP. Significa que Windows se petateó y no encontró ningún servicio escuchando en el puerto 8000.

Arranque recomendado

1. Abrir Docker Desktop.
2. Abrir la carpeta del proyecto.
3. Ejecutar "ArrancarProyecto.bat".
4. Esperas a que aparezca "centinelanetflowapi" como "healthy".
5. Abrir "http://localhost:8000"

Diagnóstico rápido

Ejecuta:

bash
docker compose ps
docker compose logs --tail=120 centinelanetflowapi


Si el contenedor de API no aparece o está en "Exited", revisar el log de la API. Si el puerto 8000 está ocupado, cerrar el proceso que lo usa o cambiar el mapeo de puerto en "compose.yml".

URLs locales

- Panel principal: "http://localhost:8000"
- Salud API: "http://localhost:8000/salud"
- API documentada: "http://localhost:8000/docs"
- Métricas Prometheus directas: "http://localhost:8000/metricas"
- Prometheus: "http://localhost:9090"
- Grafana: "http://localhost:3000"