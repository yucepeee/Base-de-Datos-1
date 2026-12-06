-- Ejecutar una sola vez conectado a una base de mantenimiento como postgres.
-- CREATE DATABASE no puede ejecutarse dentro de un bloque transaccional.
-- Operación DDL: crea la base de datos ecommerce_db fuera de una transacción.
CREATE DATABASE ecommerce_db
    WITH ENCODING 'UTF8'
         TEMPLATE template0;
