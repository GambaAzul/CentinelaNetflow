@echo off
cd /d "%~dp0"
echo Estado de contenedores:
docker compose ps
echo.
echo Prueba de salud API:
powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing http://localhost:8000/salud | Select-Object -ExpandProperty Content } catch { Write-Host $_.Exception.Message }"
echo.
echo Puertos ocupados 8000, 3000, 9090, 5432:
netstat -ano | findstr ":8000 :3000 :9090 :5432"
pause