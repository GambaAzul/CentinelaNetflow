create materialized view if not exists datamartcentinela as
select date_trunc('hour', creado) as horamedicion, puerto, categoria, count(*) as totalflujos, avg(riesgo) as riesgopromedio, sum(bytesentrada + bytessalida) as volumendatos, sum(case when riesgo >= 70 then 1 else 0 end) as eventosriesgoalto
from flujos
group by date_trunc('hour', creado), puerto, categoria;