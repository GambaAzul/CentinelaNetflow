from pathlib import Path
import csv
import random
import time

carpeta = Path("/content/errors_logs")
carpeta.mkdir(parents=True, exist_ok=True)
for indice in range(30):
    ruta = carpeta / f"lote{indice}.csv"
    with ruta.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["evento", "cantidad"])
        for _ in range(12):
            escritor.writerow([random.choice(["error", "ok", "warning"]), random.randint(1, 9)])
    time.sleep(1)