create table if not exists auditoriaingesta (
    id bigserial primary key,
    fecha timestamptz not null,
    tabla text not null,
    operacion text not null
);
create or replace function registraringesta() returns trigger language plpgsql as $$
begin
    insert into auditoriaingesta(fecha, tabla, operacion) values (now(), tg_table_name, tg_op);
    return new;
end;
$$;
drop trigger if exists triggerflujos on flujos;
create trigger triggerflujos after insert on flujos for each row execute procedure registraringesta();