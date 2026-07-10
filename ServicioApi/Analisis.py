from math import log1p

servicios = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    123: "NTP",
    135: "RPC",
    139: "NetBIOS",
    443: "HTTPS",
    445: "SMB",
    1433: "SQLServer",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    8080: "HTTPAlterno",
    8443: "HTTPSAlterno"
}

mapaMitre = {
    "Generic": ("TA0007", "Discovery", "T1595", "Active Scanning"),
    "Exploits": ("TA0001", "Initial Access", "T1190", "Exploit Public Facing Application"),
    "DoS": ("TA0040", "Impact", "T1498", "Network Denial of Service"),
    "Reconnaissance": ("TA0007", "Discovery", "T1046", "Network Service Discovery"),
    "Shellcode": ("TA0002", "Execution", "T1059", "Command and Scripting Interpreter"),
    "Normal": ("Sin táctica", "Tráfico base", "Sin técnica", "Referencia operativa"),
    "Benign": ("Sin táctica", "Tráfico base", "Sin técnica", "Referencia operativa")
}

puertosSensibles = {21, 22, 23, 25, 53, 80, 135, 139, 443, 445, 1433, 3306, 3389, 5432, 8080, 8443}

def obtenerServicio(puerto):
    return servicios.get(int(puerto), "ServicioNoCatalogado")

def estimarCategoria(dato, riesgo):
    puerto = int(dato.get("puertoDestino", dato.get("puerto", 0)))
    entrada = float(dato.get("bytesEntrada", 0))
    salida = float(dato.get("bytesSalida", 0))
    paquetesEntrada = float(dato.get("paquetesEntrada", 0))
    paquetesSalida = max(float(dato.get("paquetesSalida", 1)), 1)
    relacion = paquetesEntrada / paquetesSalida
    if riesgo < 40:
        return "Normal"
    if puerto in {80, 443, 8080, 8443} and relacion > 5:
        return "DoS"
    if puerto in {22, 445, 3389, 1433, 3306, 5432} and riesgo >= 70:
        return "Exploits"
    if entrada > salida * 6 and riesgo >= 70:
        return "Shellcode"
    if paquetesEntrada > 140 and riesgo >= 55:
        return "Reconnaissance"
    return "Generic"

def estimarRiesgo(dato):
    puerto = int(dato.get("puertoDestino", dato.get("puerto", 0)))
    protocolo = int(dato.get("protocolo", 6))
    duracion = float(dato.get("duracionMs", dato.get("duracionms", 0)))
    entrada = float(dato.get("bytesEntrada", dato.get("bytesentrada", 0)))
    salida = float(dato.get("bytesSalida", dato.get("bytessalida", 0)))
    paquetesEntrada = float(dato.get("paquetesEntrada", dato.get("paquetesentrada", 0)))
    paquetesSalida = max(float(dato.get("paquetesSalida", dato.get("paquetessalida", 1))), 1)
    factorPuerto = 18 if puerto in puertosSensibles else 5
    factorProtocolo = 12 if protocolo not in {6, 17} else 3
    factorEntrada = min(22, log1p(entrada) * 1.4)
    factorDuracion = min(15, log1p(max(duracion, 1)) * 1.05)
    factorPaquetes = min(20, (paquetesEntrada / paquetesSalida) * 4)
    factorAsimetria = min(13, max(0, entrada - salida) / 15000)
    puntaje = factorPuerto + factorProtocolo + factorEntrada + factorDuracion + factorPaquetes + factorAsimetria
    riesgo = max(1, min(100, int(round(puntaje))))
    probabilidad = round(max(0.01, min(0.99, riesgo / 100)), 4)
    nivel = "Alto" if riesgo >= 70 else "Medio" if riesgo >= 40 else "Bajo"
    categoria = estimarCategoria(dato, riesgo)
    explicacion = [
        {"variable": "Puerto", "aporte": round(factorPuerto, 2)},
        {"variable": "Protocolo", "aporte": round(factorProtocolo, 2)},
        {"variable": "Bytes entrada", "aporte": round(factorEntrada, 2)},
        {"variable": "Duración", "aporte": round(factorDuracion, 2)},
        {"variable": "Relación de paquetes", "aporte": round(factorPaquetes, 2)},
        {"variable": "Asimetría entrada salida", "aporte": round(factorAsimetria, 2)}
    ]
    return {"riesgo": riesgo, "probabilidad": probabilidad, "nivel": nivel, "categoria": categoria, "explicacion": explicacion}

def traducirMitre(categoria):
    tactica, nombretactica, tecnica, nombretecnica = mapaMitre.get(categoria, mapaMitre["Generic"])
    return {"tactica": tactica, "nombreTactica": nombretactica, "tecnica": tecnica, "nombreTecnica": nombretecnica}