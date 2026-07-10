@echo off
cd /d "%~dp0"
echo Esto reinicia contenedores y conserva el volumen de PostgreSQL.
docker compose down --remove-orphans
docker compose up -d --build
timeout /t 12 /nobreak >nul
docker compose ps
start http://localhost:8000
pause"