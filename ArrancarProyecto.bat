@echo off
cd /d "%~dp0"
echo Cerrando contenedores anteriores del proyecto...
docker compose down --remove-orphans
echo Construyendo e iniciando en segundo plano...
docker compose up -d --build
echo Esperando que la API responda...
timeout /t 12 /nobreak >nul
docker compose ps
echo.
echo Abriendo panel principal...
start http://localhost:8000
echo.
echo Si no abre, ejecuta VerificarProyecto.bat y VerLogsApi.bat
pause