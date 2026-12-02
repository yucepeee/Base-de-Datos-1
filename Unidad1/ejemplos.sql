-- ==================================================
-- EJEMPLOS DE SQL: UNIDAD 1
-- Motor utilizado: PostgreSQL
-- ==================================================

-- ==================================================
-- 1. DDL: CREACIÓN DE LA ESTRUCTURA
-- ==================================================

DROP TABLE IF EXISTS ventas;
DROP TABLE IF EXISTS productos;
DROP TABLE IF EXISTS clientes;

CREATE TABLE clientes (
    id_cliente SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    ci VARCHAR(20) NOT NULL UNIQUE,
    telefono VARCHAR(20),
    activo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE productos (
    id_producto SERIAL PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    precio NUMERIC(10,2) NOT NULL CHECK (precio > 0),
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0)
);

CREATE TABLE ventas (
    id_venta SERIAL PRIMARY KEY,
    id_cliente INTEGER NOT NULL,
    id_producto INTEGER NOT NULL,
    cantidad INTEGER NOT NULL CHECK (cantidad >= 1),
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_venta_cliente
        FOREIGN KEY (id_cliente)
        REFERENCES clientes(id_cliente)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CONSTRAINT fk_venta_producto
        FOREIGN KEY (id_producto)
        REFERENCES productos(id_producto)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- Índice para acelerar las búsquedas frecuentes por nombre.
CREATE INDEX idx_producto_nombre ON productos(nombre);


-- ==================================================
-- 2. DML: INSERCIÓN DE DATOS
-- ==================================================

INSERT INTO clientes (nombre, ci, telefono) VALUES
    ('Gabriel Arnez', '220000417', '70000001'),
    ('Maria Perez', '12345678', '70000002'),
    ('Juan Lopez', '87654321', '70000003');

INSERT INTO productos (nombre, precio, stock) VALUES
    ('Laptop Lenovo', 450.00, 10),
    ('Mouse Inalambrico', 18.50, 25),
    ('Teclado Mecanico', 75.00, 15),
    ('Monitor 24 pulgadas', 210.00, 8);


-- ==================================================
-- 3. CONSULTAS DE EJEMPLO
-- ==================================================

-- Seleccionar todos los clientes.
SELECT id_cliente, nombre, ci, telefono
FROM clientes;

-- Filtrar productos disponibles con stock mayor que cero.
SELECT nombre, precio, stock
FROM productos
WHERE stock > 0
ORDER BY precio ASC;

-- Mostrar los productos más caros primero.
SELECT nombre, precio
FROM productos
ORDER BY precio DESC;

-- Buscar nombres que comiencen con la letra M.
SELECT nombre, ci
FROM clientes
WHERE nombre LIKE 'M%';

-- Mostrar ventas junto con los nombres del cliente y del producto.
SELECT
    v.id_venta,
    c.nombre AS cliente,
    p.nombre AS producto,
    v.cantidad,
    v.fecha
FROM ventas v
INNER JOIN clientes c ON c.id_cliente = v.id_cliente
INNER JOIN productos p ON p.id_producto = v.id_producto;

-- Mostrar todos los clientes, aunque todavía no hayan realizado ventas.
SELECT
    c.nombre AS cliente,
    v.id_venta,
    v.cantidad
FROM clientes c
LEFT JOIN ventas v ON v.id_cliente = c.id_cliente;

-- Contar los clientes registrados.
SELECT COUNT(*) AS total_clientes
FROM clientes;

-- Calcular el stock total disponible.
SELECT SUM(stock) AS stock_total
FROM productos;

-- Calcular el promedio de los precios de los productos.
SELECT AVG(precio) AS precio_promedio
FROM productos;


-- ==================================================
-- 4. AGREGACIÓN Y AGRUPAMIENTO
-- ==================================================

-- Cantidad total vendida por producto.
SELECT
    p.nombre AS producto,
    SUM(v.cantidad) AS unidades_vendidas
FROM ventas v
INNER JOIN productos p ON p.id_producto = v.id_producto
GROUP BY p.nombre
ORDER BY unidades_vendidas DESC;

-- Productos que hayan vendido más de una unidad en total.
SELECT
    p.nombre AS producto,
    SUM(v.cantidad) AS unidades_vendidas
FROM ventas v
INNER JOIN productos p ON p.id_producto = v.id_producto
GROUP BY p.nombre
HAVING SUM(v.cantidad) > 1;


-- ==================================================
-- 5. EJEMPLO DE TRANSACCIÓN ACID
-- ==================================================

-- Una venta modifica la tabla ventas y el stock. Ambas operaciones
-- deben confirmarse juntas o revertirse juntas.

BEGIN;

INSERT INTO ventas (id_cliente, id_producto, cantidad)
VALUES (1, 2, 3);

UPDATE productos
SET stock = stock - 3
WHERE id_producto = 2
  AND stock >= 3;

-- Si todas las operaciones son válidas:
COMMIT;

-- Si ocurre un error o el stock no es suficiente:
-- ROLLBACK;


-- ==================================================
-- 6. VISTAS Y SEGURIDAD
-- ==================================================

-- Vista pública para mostrar solamente el catálogo disponible.
CREATE OR REPLACE VIEW catalogo_publico AS
SELECT
    id_producto,
    nombre,
    precio,
    stock
FROM productos
WHERE stock > 0;

SELECT * FROM catalogo_publico;

-- Ejemplo de permisos. Se ejecuta como administrador:
-- CREATE ROLE vendedor LOGIN;
-- GRANT SELECT, INSERT, UPDATE ON clientes, productos, ventas TO vendedor;
-- GRANT USAGE, SELECT ON SEQUENCE ventas_id_venta_seq TO vendedor;