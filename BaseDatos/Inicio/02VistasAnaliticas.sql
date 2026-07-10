create or replace view vistaflujosanaliticos as
select id, creado, iporigen, ipdestino, puerto, protocolo, duracionms, bytesentrada, bytessalida, paquetesentrada, paquetessalida, categoria, confianza, riesgo, nivelriesgo, origen,
case when riesgo >= 70 then 1 else 0 end as esriesgoalto,
case when puerto in (80,443,8080,8443) then 'Web' when puerto in (1433,3306,5432) then 'BaseDatos' when puerto in (22,3389) then 'AccesoRemoto' else 'Infraestructura' end as familiadeservicio
from flujos;