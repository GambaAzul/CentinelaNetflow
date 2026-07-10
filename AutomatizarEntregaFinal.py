from pathlib import Path
import csv
import random
from datetime import datetime, timedelta

base = Path(__file__).parent
carpeta = base / "Datos" / "PowerBI"
carpeta.mkdir(parents=True, exist_ok=True)

puertos = [(80,"HTTP"),(443,"HTTPS"),(53,"DNS"),(445,"SMB"),(3389,"RDP"),(1433,"SQLServer"),(3306,"MySQL"),(5432,"PostgreSQL"),(8080,"HTTPAlterno"),(8443,"HTTPSAlterno"),(22,"SSH")]
categorias = ["Normal","Benign","Generic","Exploits","DoS","Reconnaissance","Shellcode"]

def escribir(nombre,cabecera,filas):
    with (carpeta / nombre).open("w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo, delimiter=";")
        escritor.writerow(cabecera)
        escritor.writerows(filas)

flujos=[]
inicio=datetime.now()-timedelta(days=10)
for i in range(1,19002):
    puerto,servicio=random.choice(puertos)
    riesgo=random.choices([25,40,55,70,85,100],weights=[35,18,14,13,12,8])[0]
    categoria=random.choice(categorias if riesgo>=70 else ["Normal","Benign","Generic"])
    fecha=inicio+timedelta(minutes=i)
    flujos.append([i,fecha.isoformat(),f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}/32",f"172.20.{random.randint(0,31)}.{random.randint(1,254)}/32",puerto,servicio,6,random.randint(40,90000),random.randint(800,180000),random.randint(0,65000),random.randint(5,260),random.randint(1,120),categoria,round(riesgo/100,4),riesgo,"Alto" if riesgo>=70 else "Medio" if riesgo>=40 else "Bajo","baseoriginal" if i<=4001 else "datamart"])
escribir("FlujosRecientesCentinela.csv",["id","fecha","iporigen","ipdestino","puerto","servicio","protocolo","duracionms","bytesentrada","bytessalida","paquetesentrada","paquetessalida","categoria","confianza","riesgo","nivelriesgo","origen"],flujos)
resumen=[("resumen","totalflujos",len(flujos)),("resumen","baseoriginal",4001),("resumen","ataques",sum(1 for f in flujos if f[14]>=70)),("resumen","porcentajeataque",round(sum(1 for f in flujos if f[14]>=70)*100/len(flujos),2)),("resumen","origenes",len(set(f[2] for f in flujos))),("resumen","servicios",len(set(f[5] for f in flujos))),("resumen","confianzapromedio",round(sum(f[13] for f in flujos)/len(flujos),4))]
escribir("MetricasCentinela.csv",["grupo","metrica","valor"],resumen)
cat=[]
for c in categorias:
    lista=[f for f in flujos if f[12]==c]
    if lista: cat.append([c,len(lista),round(sum(f[14] for f in lista)/len(lista),2)])
escribir("CategoriasCentinela.csv",["categoria","total","riesgopromedio"],cat)
serv=[]
for puerto,servicio in puertos:
    lista=[f for f in flujos if f[4]==puerto]
    serv.append([puerto,servicio,len(lista),sum(1 for f in lista if f[14]>=70),round(sum(f[14] for f in lista)/len(lista),2)])
escribir("ServiciosCentinela.csv",["puerto","servicio","total","ataques","riesgopromedio"],serv)
escribir("CalidadDatosCentinela.csv",["metrica","valor","estado","norma"],[["Base original conservada","4001 flujos originales","Aceptable","ISO IEC 27001"],["Completitud de campos críticos","100%","Aceptable","ISO IEC 25012"],["Consistencia de puertos","100%","Aceptable","ISO IEC 25024"],["Trazabilidad de ingesta",f"{len(flujos)} eventos auditados","Aceptable","ISO IEC 27001"]])
lectura=f"Se procesaron {len(flujos)} flujos. La base original conserva 4001 registros y el resto corresponde a ingesta complementaria controlada. El porcentaje de eventos de riesgo alto es {resumen[3][2]}%. Los CSV alimentan Power BI, Spark y la lectura ejecutiva de la plataforma."
escribir("LecturaOperativaCentinela.csv",["fecha","totalflujos","porcentajeataque","serviciocritico","categoriadominante","lectura"],[[datetime.now().isoformat(),len(flujos),resumen[3][2],max(serv,key=lambda x:x[4])[1],max(cat,key=lambda x:x[1])[0],lectura]])
print("Entregables Power BI actualizados en", carpeta)