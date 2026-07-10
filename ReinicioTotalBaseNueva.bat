@echo off
cd /d "%~dp0"
echo ADVERTENCIA: esto elimina el volumen local de PostgreSQL y vuelve a sembrar datos.
pause
docker compose down -v --remove-orphans
docker compose up -d --build
timeout /t 18 /nobreak >nul
docker compose ps
start http://localhost:8000
pause