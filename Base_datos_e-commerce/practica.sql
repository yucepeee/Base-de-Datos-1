-- Para cambiar el nombre de una tabla
ALTER TABLE producto RENAME TO productos;

-- Para añadir una nueva columna a una tabla
ALTER TABLE productos ADD COLUMN telefono VARCHAR(20);

-- Para cambiar el tipo de dato de una columna
alter table productos add column edad type smallint;

-- Elimina una columna especifica de una tabla 
alter table productos drop column telefono;

-- Elimina la tabla especificada
drop table productos;

select * from productos;

select nombre, precio, stock from productos;

select * from productos where stock < 10;

-- asc/desc
select * from productos order by nombre asc; 
select * from productos limit 4;

-- 'A%' nombres que terminan en A, '%A' nombres que terminan en A, '%A%' nombres que contienen A
select * from productos where nombre like 'A%'; 

update productos set nombre = 'Nuevo Nombre', stock = 5 where id_producto = 'P001';

delete from productos where id_producto = 'P001';

