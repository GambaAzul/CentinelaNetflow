import os
import random
import time
from datetime import datetime, timedelta, timezone
from psycopg2 import connect
from psycopg2.extras import RealDictCursor, execute_values
from Analisis import estimarRiesgo

configuracion = {
    "host": os.getenv("BASEDATOS_HOST", "localhost"),
    "dbname": os.getenv("BASEDATOS_NOMBRE", "centinela"),
    "user": os.getenv("BASEDATOS_USUARIO", "centinela"),
    "password": os.getenv("BASEDATOS_CLAVE", "centinela"),
    "port": int(os.getenv("BASEDATOS_PUERTO", "5432"))
}

puertos = [21, 22, 25, 53, 80, 123, 135, 139, 443, 445, 1433, 3306, 3389, 5432, 8080, 8443]
serviciosPesos = [2, 12, 2, 18, 25, 1, 2, 2, 21, 8, 3, 3, 7, 3, 5, 3]

categoriasBase = ["Benign", "Normal", "Generic", "Exploits", "DoS", "Reconnaissance", "Shellcode"]

def obtenerConexion():
    return connect(**configuracion)

def esperarBase():
    ultimo = None
    for _ in range(40):
        try:
            conexion = obtenerConexion()
            conexion.close()
            return
        except Exception as error:
            ultimo = error
            time.sleep(1)
    raise ultimo

def ejecutar(sql, parametros=None):
    with obtenerConexion() as conexion:
        with conexion.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql, parametros or {})
            if cursor.description:
                return cursor.fetchall()
            return []

def uno(sql, parametros=None):
    datos = ejecutar(sql, parametros)
    return datos[0] if datos else None

def crearEstructura():
    ejecutar('''
    create table if not exists flujos (
        id bigserial primary key,
        creado timestamptz not null,
        iporigen text not null,
        ipdestino text not null,
        puerto integer not null,
        protocolo integer not null,
        duracionms integer not null,
        bytesentrada integer not null,
        bytessalida integer not null,
        paquetesentrada integer not null,
        paquetessalida integer not null,
        categoria text not null,
        confianza numeric(8,4) not null,
        riesgo integer not null,
        nivelriesgo text not null,
        origen text not null
    );
    create table if not exists acciones (
        id bigserial primary key,
        fecha timestamptz not null,
        accion text not null,
        objetivo text not null,
        severidad text not null,
        estado text not null,
        flujoid bigint
    );
    create table if not exists lecturas (
        id bigserial primary key,
        fecha timestamptz not null,
        totalflujos integer not null,
        porcentajeataque numeric(8,4) not null,
        serviciocritico text not null,
        categoriadominante text not null,
        lectura text not null
    );
    create index if not exists idxflujoscreado on flujos(creado);
    create index if not exists idxflujosriesgo on flujos(riesgo);
    create index if not exists idxflujospuerto on flujos(puerto);
    create index if not exists idxflujoscategoria on flujos(categoria);
    ''')

def ipInterna():
    return f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}/32"

def ipDestino():
    return f"172.20.{random.randint(0,31)}.{random.randint(1,254)}/32"

def generarFlujo(nivel="mixto", origen="base"):
    nivel = (nivel or "mixto").lower()
    if nivel == "bajo":
        puerto = random.choices([53, 80, 443, 123], weights=[35, 25, 35, 5])[0]
        entrada = random.randint(900, 22000)
        salida = random.randint(700, 18000)
        paquetesentrada = random.randint(8, 70)
        paquetessalida = random.randint(8, 65)
        duracion = random.randint(40, 3500)
    elif nivel == "medio":
        puerto = random.choices([22, 53, 80, 443, 445, 3389, 8080], weights=[8, 12, 25, 20, 12, 10, 13])[0]
        entrada = random.randint(18000, 95000)
        salida = random.randint(2000, 35000)
        paquetesentrada = random.randint(60, 190)
        paquetessalida = random.randint(8, 70)
        duracion = random.randint(1200, 16000)
    elif nivel == "alto":
        puerto = random.choices([80, 443, 445, 1433, 3306, 3389, 5432, 8080, 8443], weights=[22, 18, 12, 10, 8, 12, 8, 6, 4])[0]
        entrada = random.randint(85000, 520000)
        salida = random.randint(0, 15000)
        paquetesentrada = random.randint(160, 900)
        paquetessalida = random.randint(1, 60)
        duracion = random.randint(6000, 145000)
    else:
        puerto = random.choices(puertos, weights=serviciosPesos)[0]
        entrada = random.randint(800, 180000)
        salida = random.randint(0, 65000)
        paquetesentrada = random.randint(5, 260)
        paquetessalida = random.randint(1, 120)
        duracion = random.randint(30, 60000)
    protocolo = random.choices([6, 17, 1], weights=[75, 22, 3])[0]
    dato = {"puertoDestino": puerto, "protocolo": protocolo, "duracionMs": duracion, "bytesEntrada": entrada, "bytesSalida": salida, "paquetesEntrada": paquetesentrada, "paquetesSalida": paquetessalida}
    resultado = estimarRiesgo(dato)
    return (datetime.now(timezone.utc), ipInterna(), ipDestino(), puerto, protocolo, duracion, entrada, salida, paquetesentrada, paquetessalida, resultado["categoria"], resultado["probabilidad"], resultado["riesgo"], resultado["nivel"], origen)

def insertarFlujos(cantidad, nivel="mixto", origen="sintetico"):
    filas = [generarFlujo(nivel, origen) for _ in range(max(1, min(int(cantidad), 1000)))]
    with obtenerConexion() as conexion:
        with conexion.cursor() as cursor:
            execute_values(cursor, '''
            insert into flujos (creado, iporigen, ipdestino, puerto, protocolo, duracionms, bytesentrada, bytessalida, paquetesentrada, paquetessalida, categoria, confianza, riesgo, nivelriesgo, origen)
            values %s
            ''', filas)
    return len(filas)

def sembrar():
    total = uno("select count(*) as total from flujos")["total"]
    if total:
        return
    inicio = datetime.now(timezone.utc) - timedelta(days=30)
    filas = []
    for indice in range(4001):
        fila = list(generarFlujo("bajo", "baseoriginal"))
        fila[0] = inicio + timedelta(minutes=indice * 10)
        if random.random() < 0.08:
            fila = list(generarFlujo("medio", "baseoriginal"))
            fila[0] = inicio + timedelta(minutes=indice * 10)
        filas.append(tuple(fila))
    for indice in range(15000):
        nivel = random.choices(["bajo", "medio", "alto"], weights=[68, 22, 10])[0]
        fila = list(generarFlujo(nivel, "datamart"))
        fila[0] = datetime.now(timezone.utc) - timedelta(minutes=random.randint(0, 1440))
        filas.append(tuple(fila))
    with obtenerConexion() as conexion:
        with conexion.cursor() as cursor:
            execute_values(cursor, '''
            insert into flujos (creado, iporigen, ipdestino, puerto, protocolo, duracionms, bytesentrada, bytessalida, paquetesentrada, paquetessalida, categoria, confianza, riesgo, nivelriesgo, origen)
            values %s
            ''', filas, page_size=1000)

def iniciarBase():
    esperarBase()
    crearEstructura()
    sembrar()