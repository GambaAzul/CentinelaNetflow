const estado={temporizador:null,insertados:0,flujo:null,fallos:[]};
const qs=s=>document.querySelector(s);
const qsa=s=>Array.from(document.querySelectorAll(s));
async function api(ruta,opciones){const r=await fetch(ruta,opciones);if(!r.ok)throw new Error(`${ruta} ${r.status}`);return await r.json()}
async function apiValor(ruta,respaldo,opciones){try{return await api(ruta,opciones)}catch(error){estado.fallos.push(error.message);return respaldo}}
function numero(n){return new Intl.NumberFormat('es-PE').format(Math.round(Number(n)||0))}
function porcentaje(n){return `${Number(n||0).toFixed(2)}%`}
function kpi(titulo,valor){return `<article><span>${titulo}</span><strong>${valor}</strong></article>`}
function card(titulo,detalle){return `<article class="filaCard"><strong>${titulo}</strong><p>${detalle}</p></article>`}
function tablaVacia(columnas,texto){return `<tr><td colspan="${columnas}">${texto}</td></tr>`}
function nombreNivel(nivel){return nivel==='mixto'?'Mixta':nivel==='bajo'?'Baja':nivel==='medio'?'Media':nivel==='alto'?'Alta':nivel}
function limpiarCanvas(canvas){const c=canvas.getContext('2d');c.clearRect(0,0,canvas.width,canvas.height);c.fillStyle='#111820';c.fillRect(0,0,canvas.width,canvas.height);c.strokeStyle='#313338';c.lineWidth=1;for(let i=0;i<8;i++){let y=30+i*(canvas.height-50)/7;c.beginPath();c.moveTo(28,y);c.lineTo(canvas.width-20,y);c.stroke()}return c}
function lienzoMensaje(canvas,texto){const c=limpiarCanvas(canvas);c.fillStyle='#b5bac1';c.font='bold 16px system-ui';c.fillText(texto,30,55)}
function linea(canvas,datos){if(!datos.length){lienzoMensaje(canvas,'Esperando serie temporal');return}const c=limpiarCanvas(canvas);const max=Math.max(...datos.map(d=>Number(d.total)),1);const maxA=Math.max(...datos.map(d=>Number(d.ataques)),1);function ruta(campo,maximo,color){c.strokeStyle=color;c.lineWidth=4;c.beginPath();datos.forEach((d,i)=>{const x=45+i*(canvas.width-85)/Math.max(datos.length-1,1);const y=canvas.height-35-(Number(d[campo])/maximo)*(canvas.height-75);if(i===0)c.moveTo(x,y);else c.lineTo(x,y)});c.stroke()}ruta('total',max,'#5865f2');ruta('ataques',maxA,'#fee75c');c.fillStyle='#b5bac1';c.fillText('Total',35,canvas.height-12);c.fillStyle='#5865f2';c.fillRect(75,canvas.height-20,16,6);c.fillStyle='#b5bac1';c.fillText('Riesgo alto',110,canvas.height-12);c.fillStyle='#fee75c';c.fillRect(190,canvas.height-20,16,6)}
function barras(canvas,datos,campo,nombre){if(!datos.length){lienzoMensaje(canvas,'Esperando distribución por categoría');return}const c=limpiarCanvas(canvas);const max=Math.max(...datos.map(d=>Number(d[campo])),1);datos.slice(0,8).forEach((d,i)=>{const y=42+i*25;const ancho=(Number(d[campo])/max)*(canvas.width-220);c.fillStyle='#313338';c.fillRect(160,y,canvas.width-220,13);c.fillStyle=['#5865f2','#57f287','#fee75c','#eb459e','#f23f42','#a855f7','#57f287','#dbdee1'][i%8];c.fillRect(160,y,ancho,13);c.fillStyle='#dbdee1';c.fillText(d[nombre],25,y+11);c.fillText(numero(d[campo]),170+ancho,y+11)})}
function matriz(canvas,d){const c=limpiarCanvas(canvas);const datos=d||{tp:0,fp:0,fn:0,tn:0};const items=[['TP',datos.tp,'#57f287'],['FP',datos.fp,'#fee75c'],['FN',datos.fn,'#ff914d'],['TN',datos.tn,'#5865f2']];items.forEach((x,i)=>{const px=80+(i%2)*105;const py=70+Math.floor(i/2)*82;c.fillStyle=x[2];c.fillRect(px,py,80,60);c.fillStyle='#111214';c.font='bold 22px system-ui';c.fillText(x[0],px+16,py+25);c.fillText(numero(x[1]),px+16,py+50)});c.fillStyle='#dbdee1';c.font='bold 14px system-ui';c.fillText('Matriz de confusión',25,25)}
function confianza(canvas,datos){if(!datos.length){lienzoMensaje(canvas,'Esperando distribución de confianza');return}const c=limpiarCanvas(canvas);const max=Math.max(...datos.map(d=>Number(d.total)),1);datos.forEach((d,i)=>{const x=55+i*58;const h=(Number(d.total)/max)*140;c.fillStyle='#a855f7';c.fillRect(x,190-h,38,h);c.fillStyle='#dbdee1';c.fillText(numero(d.total),x,185-h);c.fillText(`${(i*0.2).toFixed(1)}-${((i+1)*0.2).toFixed(1)}`,x-8,210)});c.fillStyle='#dbdee1';c.font='bold 14px system-ui';c.fillText('Distribución de confianza',25,25)}
function grafo(canvas,datos){const nodos=(datos&&datos.nodos)||[];const aristas=(datos&&datos.aristas)||[];if(!nodos.length){lienzoMensaje(canvas,'Esperando topología de flujos');return}const c=limpiarCanvas(canvas);const w=canvas.width,h=canvas.height;const origenes=nodos.filter(n=>n.tipo==='origen').slice(0,21);const destinos=nodos.filter(n=>n.tipo==='destino').slice(0,21);const pos={};origenes.forEach((n,i)=>pos[n.id]={x:95,y:40+i*((h-80)/Math.max(origenes.length-1,1))});destinos.forEach((n,i)=>pos[n.id]={x:w-95,y:40+i*((h-80)/Math.max(destinos.length-1,1))});aristas.forEach(a=>{const o=pos[a.origen],d=pos[a.destino];if(!o||!d)return;c.strokeStyle=Number(a.ataques)>0?'#f23f42':'#5865f2';c.globalAlpha=Number(a.ataques)>0?0.85:0.35;c.lineWidth=Math.max(1,Math.min(7,Number(a.riesgo)/18));c.beginPath();c.moveTo(o.x,o.y);c.lineTo(d.x,d.y);c.stroke()});c.globalAlpha=1;Object.entries(pos).forEach(([id,p])=>{c.fillStyle='#f23f42';c.beginPath();c.arc(p.x,p.y,8,0,Math.PI*2);c.fill();c.strokeStyle='#dbdee1';c.stroke();c.fillStyle='#dbdee1';c.font='11px system-ui';c.fillText(id,p.x+(p.x<w/2?-70:12),p.y+4)});c.fillStyle='#dbdee1';c.font='bold 14px system-ui';c.fillText('Grafo priorizado por riesgo, volumen y rutas con riesgo',25,25)}
function explicacion(canvas,datos){if(!datos.length){lienzoMensaje(canvas,'Calcula una predicción para ver la explicación');return}const c=limpiarCanvas(canvas);const max=Math.max(...datos.map(d=>Number(d.aporte)),1);datos.forEach((d,i)=>{const y=42+i*27;const ancho=(Number(d.aporte)/max)*(canvas.width-220);c.fillStyle='#5865f2';c.fillRect(180,y,ancho,15);c.fillStyle='#dbdee1';c.fillText(d.variable,20,y+12);c.fillText(d.aporte,190+ancho,y+12)})}
function serviciosTabla(servicios){return servicios.length?servicios.map(s=>`<tr><td>${s.puerto}</td><td>${s.servicio}</td><td>${numero(s.ataques)}</td><td>${s.riesgo}</td></tr>`).join(''):tablaVacia(4,'Sin servicios calculados')}
function lecturaRespaldo(resumen){const total=numero(resumen.totalFlujos||0);const porcentaje=porcentaje(resumen.porcentajeAtaque||0);return `Se procesaron ${total} flujos. La proporción actual de eventos con riesgo alto es ${porcentaje}. La lectura ejecutiva queda vinculada a los CSV exportables, al pipeline y a los indicadores visibles del tablero.`}
async function cargar(){estado.fallos=[];const consulta=qs('#consulta')?qs('#consulta').value:'src:10.* riesgo>70';const [res,pip,cat,series,mit,ven,gra,ml,nor,cal,ano,acc,bus,lec,serv]=await Promise.all([
apiValor('/api/resumen',{totalFlujos:0,baseOriginal:0,ataques:0,porcentajeAtaque:0,origenes:0,servicios:0,confianzaPromedio:0}),
apiValor('/api/pipeline',{eventos5min:0,eventos1h:0,ingestasAuditadas:0,promedioPorMinuto:0,latenciaClasificacionMs:0,alertasAltas:0,componentes:[]}),
apiValor('/api/categorias',[]),
apiValor('/api/series',[]),
apiValor('/api/mitre',[]),
apiValor('/api/ventanas',[]),
apiValor('/api/grafo',{nodos:[],aristas:[],resumen:{nodos:0,rutas:0,rutasAtaque:0,riesgoMaximo:0}}),
apiValor('/api/mlops',{precision:0,recall:0,f1:0,exactitud:0,auc:0,matriz:{tp:0,fp:0,fn:0,tn:0},distribucion:[]}),
apiValor('/api/normas',[]),
apiValor('/api/calidad',[]),
apiValor('/api/anomalias',[]),
apiValor('/api/acciones',[]),
apiValor('/api/busqueda?consulta='+encodeURIComponent(consulta),[]),
apiValor('/api/lectura',null),
apiValor('/api/servicios',[])
]);
qs('#kpis').innerHTML=[kpi('Flujos',numero(res.totalFlujos)),kpi('Base original',numero(res.baseOriginal)),kpi('Riesgo alto',numero(res.ataques)),kpi('Porcentaje riesgo',porcentaje(res.porcentajeAtaque)),kpi('Orígenes únicos',numero(res.origenes)),kpi('Servicios',numero(res.servicios)),kpi('Confianza',Number(res.confianzaPromedio||0).toFixed(3))].join('');
qs('#pipelineDatos').innerHTML=[kpi('Eventos en 5 min',numero(pip.eventos5min)),kpi('Eventos en 1 h',numero(pip.eventos1h)),kpi('Ingestas auditadas',numero(pip.ingestasAuditadas)),kpi('Promedio por minuto',pip.promedioPorMinuto),kpi('Latencia clasificación',`${pip.latenciaClasificacionMs} ms`),kpi('Alertas altas',numero(pip.alertasAltas))].join('');
qs('#componentes').innerHTML=pip.componentes.length?pip.componentes.map(c=>`<article><strong>${c.nombre}</strong><span class="ok">${c.estado}</span><p>${c.detalle}</p></article>`).join(''):card('Componentes','Esperando verificación del pipeline');
linea(qs('#serieCanvas'),series);
barras(qs('#categoriaCanvas'),cat,'total','categoria');
qs('#lecturaTexto').textContent=lec&&lec.lectura?lec.lectura:lecturaRespaldo(res);
grafo(qs('#grafoCanvas'),gra);
qs('#grafoResumen').innerHTML=[kpi('Nodos',numero(gra.resumen.nodos)),kpi('Rutas',numero(gra.resumen.rutas)),kpi('Rutas con riesgo',numero(gra.resumen.rutasAtaque)),kpi('Riesgo máximo',numero(gra.resumen.riesgoMaximo))].join('');
qs('#rutasCriticas').innerHTML=gra.aristas.length?gra.aristas.slice(0,3).map(a=>card(`${a.origen} → ${a.destino}`,`Conexiones ${a.conexiones} · eventos con riesgo ${a.ataques} · riesgo ${a.riesgo} · volumen ${numero(a.volumen)} bytes`)).join(''):card('Rutas críticas','Sin rutas priorizadas todavía');
qs('#anomalias').innerHTML=ano.length?ano.map(a=>card(a.titulo,`${a.detalle}<br>${a.categoria}`)).join(''):card('Sin anomalías visibles','Ejecuta una carga controlada para generar eventos recientes');
qs('#mitre').innerHTML=mit.length?mit.map(m=>card(`${m.categoria} · ${m.tactica} · ${m.tecnica}`,`${m.nombreTactica} / ${m.nombreTecnica}<br>${numero(m.total)} eventos`)).join(''):card('MITRE','Sin categorías suficientes');
qs('#mlopsDatos').innerHTML=[kpi('Precisión',porcentaje(Number(ml.precision)*100)),kpi('Recall',porcentaje(Number(ml.recall)*100)),kpi('F1 score',porcentaje(Number(ml.f1)*100)),kpi('Exactitud',porcentaje(Number(ml.exactitud)*100)),kpi('AUC estimada',porcentaje(Number(ml.auc)*100))].join('');
matriz(qs('#matrizCanvas'),ml.matriz);
confianza(qs('#confianzaCanvas'),ml.distribucion||[]);
qs('#ventanas').innerHTML=ven.length?ven.slice(0,7).map(v=>card(`Puerto ${v.puerto} · ${v.servicio}`,`Actual ${numero(v.actual)} vs histórico ${numero(v.historico)}<br>Desviación ${v.desviacion}%`)).join(''):card('Ventanas de tiempo','Sin ventana reciente calculada');
qs('#servicios').innerHTML=serviciosTabla(serv);
qs('#normas').innerHTML=nor.length?nor.map(n=>card(n.norma,n.detalle)).join(''):card('Normas','Sin datos de normas');
qs('#calidad').innerHTML=cal.length?cal.map(c=>`<tr><td>${c.metrica}</td><td>${c.valor}</td><td>${c.estado}</td><td>${c.norma}</td></tr>`).join(''):tablaVacia(4,'Sin métricas de calidad');
qs('#busquedaResultados').innerHTML=bus.length?bus.map(f=>`<tr><td>${f.id}</td><td>${f.ipOrigen}</td><td>${f.ipDestino}</td><td>${f.puerto}</td><td>${f.categoria}</td><td>${f.riesgo}</td><td>${f.nivel}</td></tr>`).join(''):tablaVacia(7,'Sin coincidencias para la consulta');
const alertas=await apiValor('/api/alertas',[]);
qs('#tablaAlertas').innerHTML=alertas.length?alertas.map(f=>`<tr><td>#${f.id}</td><td>${f.origen}</td><td>${f.destino}</td><td>${f.servicio}</td><td>${f.categoria}</td><td><span class="riesgoAlto">${f.riesgo} · ${f.nivel}</span></td><td><button class="seleccionar" data-id="${f.id}" data-texto="flujo ${f.id} · ${f.origen} → ${f.destino} · riesgo ${f.riesgo}">Seleccionar</button></td></tr>`).join(''):tablaVacia(7,'Sin alertas recientes');
qs('#accionesRecientes').innerHTML=acc.length?acc.map(a=>`<tr><td>${a.fecha}</td><td>${a.accion}</td><td>${a.objetivo}</td><td>${a.severidad}</td><td>${a.estado}</td></tr>`).join(''):tablaVacia(5,'Aún no se registran decisiones operativas.');
qs('#pulsoDetalle').textContent=bus[0]?`${bus[0].ipOrigen} → ${bus[0].ipDestino} · puerto ${bus[0].puerto} · riesgo ${bus[0].riesgo}`:'Esperando datos priorizados';
if(estado.fallos.length)qs('#modoDetalle').textContent=`Panel activo con ${estado.fallos.length} consulta(s) en respaldo`;
}
async function ciclo(nivel){await apiValor('/api/sintetico',{insertados:0,nivel},{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({nivel,cantidad:nivel==='alto'?8:nivel==='medio'?5:nivel==='bajo'?3:4})});estado.insertados++;qs('#modoTitulo').textContent=nombreNivel(nivel);qs('#modoDetalle').textContent=`${estado.insertados} microcargas procesadas`;await cargar()}
qsa('[data-demo]').forEach(b=>b.addEventListener('click',()=>{clearInterval(estado.temporizador);estado.insertados=0;const nivel=b.dataset.demo;qs('#modoTitulo').textContent=nombreNivel(nivel);qs('#modoDetalle').textContent='Ingesta automática activa';ciclo(nivel);estado.temporizador=setInterval(()=>ciclo(nivel),2500)}));
qs('#detenerDemo').addEventListener('click',()=>{clearInterval(estado.temporizador);estado.temporizador=null;qs('#modoTitulo').textContent='Pausada';qs('#modoDetalle').textContent='Sin cargas automáticas'});
qs('#consultar').addEventListener('click',cargar);
document.addEventListener('click',e=>{const b=e.target.closest('.seleccionar');if(!b)return;estado.flujo=Number(b.dataset.id);qs('#objetivoActual').textContent=`Objetivo actual: ${b.dataset.texto}`});
qsa('[data-accion]').forEach(b=>b.addEventListener('click',async()=>{if(!estado.flujo){qs('#objetivoActual').textContent='Primero selecciona una alerta de la tabla.';return}await apiValor('/api/accion',{},{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({flujoId:estado.flujo,accion:b.dataset.accion})});await cargar()}));
qs('#generarReporte').addEventListener('click',()=>{if(estado.flujo)location.href=`/api/reporte/${estado.flujo}`;else qs('#objetivoActual').textContent='Selecciona una alerta antes de generar el JSON.'});
qs('#formularioPrediccion').addEventListener('submit',async e=>{e.preventDefault();const datos=Object.fromEntries(new FormData(e.target).entries());Object.keys(datos).forEach(k=>datos[k]=Number(datos[k]));const r=await apiValor('/api/predecir',{explicacion:[]},{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(datos)});explicacion(qs('#explicacionCanvas'),r.explicacion||[])});
qs('#inyectarFlujo').addEventListener('click',async()=>{const datos=Object.fromEntries(new FormData(qs('#formularioPrediccion')).entries());Object.keys(datos).forEach(k=>datos[k]=Number(datos[k]));await apiValor('/api/inyectar',{},{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(datos)});await cargar()});
cargar();
setInterval(cargar,10000);