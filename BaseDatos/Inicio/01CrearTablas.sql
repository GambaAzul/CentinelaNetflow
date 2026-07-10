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
create index if not exists idxflujoscreado on flujos(creado);
create index if not exists idxflujosriesgo on flujos(riesgo);
create index if not exists idxflujospuerto on flujos(puerto);
create index if not exists idxflujoscategoria on flujos(categoria);