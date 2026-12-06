-- Consultas y ejemplos de practica para el proyecto e-commerce.
-- Ejecutar en ecommerce_db despues de 04_seed_data.sql.
-- Los datos de negocio no quedan alterados: el ejemplo de venta termina con ROLLBACK.
-- El ejemplo de COMMIT usa una tabla temporal que se elimina al terminar el archivo.

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Productos por rango de precio' AS ejemplo;
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT id_producto, nombre, precio_bob, stock_fisico
FROM productos
WHERE activo = TRUE
  AND precio_bob BETWEEN 500 AND 3000
ORDER BY precio_bob DESC, nombre
LIMIT 10 OFFSET 0;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Pedidos pendientes mas recientes' AS ejemplo;
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT id_pedido, ci_cliente, fecha_pedido, tipo_entrega, nombre_destinatario
FROM pedidos
WHERE estado = 'pendiente'
ORDER BY fecha_pedido DESC
LIMIT 5;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'INNER JOIN: detalle de pedidos con cliente y producto' AS ejemplo;
SELECT
    pe.id_pedido,
    c.nombre_cliente,
    pe.estado,
    pr.nombre AS producto,
    d.cantidad,
    d.precio_unitario_bob,
    d.cantidad * d.precio_unitario_bob AS subtotal_bob
FROM pedidos pe
INNER JOIN clientes c ON c.ci = pe.ci_cliente
INNER JOIN detalle_pedido d ON d.id_pedido = pe.id_pedido
INNER JOIN productos pr ON pr.id_producto = d.id_producto
ORDER BY pe.id_pedido, pr.nombre;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'LEFT JOIN: productos y unidades reservadas' AS ejemplo;
SELECT
    pr.id_producto,
    pr.nombre,
    COALESCE(SUM(d.cantidad) FILTER (WHERE pe.estado = 'pendiente'), 0)::INTEGER AS unidades_reservadas
FROM productos pr
LEFT JOIN detalle_pedido d ON d.id_producto = pr.id_producto
LEFT JOIN pedidos pe ON pe.id_pedido = d.id_pedido
GROUP BY pr.id_producto, pr.nombre
ORDER BY unidades_reservadas DESC, pr.nombre
LIMIT 15;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'RIGHT JOIN: todos los pedidos, tengan venta o no' AS ejemplo;
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT pe.id_pedido, pe.estado, v.id_venta, v.medio_pago
FROM ventas v
RIGHT JOIN pedidos pe ON pe.id_pedido = v.id_pedido
ORDER BY pe.id_pedido;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'FULL JOIN: importadoras y productos relacionados' AS ejemplo;
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT i.nombre AS importadora, pr.id_producto, pr.nombre AS producto
FROM importadoras i
FULL JOIN productos pr ON pr.id_importadora = i.id_importadora
ORDER BY i.nombre NULLS LAST, pr.id_producto NULLS LAST;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Agregacion: cantidad, precio promedio y stock por categoria' AS ejemplo;
SELECT
    CASE
        WHEN id_producto LIKE 'CEL-%' THEN 'Celulares'
        WHEN id_producto LIKE 'PAR-%' THEN 'Parlantes'
        WHEN id_producto LIKE 'AUD-%' THEN 'Audifonos'
        WHEN id_producto LIKE 'LAP-%' THEN 'Laptops'
        ELSE 'Partes_PC'
    END AS categoria,
    COUNT(*) AS cantidad_productos,
    ROUND(AVG(precio_bob), 2) AS precio_promedio_bob,
    SUM(stock_fisico) AS stock_fisico_total
FROM productos
GROUP BY categoria
HAVING COUNT(*) >= 5
ORDER BY cantidad_productos DESC, categoria;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Agregacion: ingresos registrados por medio de pago' AS ejemplo;
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT medio_pago, COUNT(*) AS ventas, SUM(total_bob) AS ingresos_bob
FROM vista_ventas
GROUP BY medio_pago
HAVING SUM(total_bob) > 0
ORDER BY ingresos_bob DESC;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'COMMIT: transaccion atomica en una tabla temporal' AS ejemplo;
-- Operación DDL: crea una tabla temporal exclusiva de la sesión actual.
CREATE TEMPORARY TABLE demo_transaccion (
    id INTEGER PRIMARY KEY,
    descripcion TEXT NOT NULL,
    estado TEXT NOT NULL
);

BEGIN;
-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO demo_transaccion (id, descripcion, estado)
VALUES (1, 'Pedido de practica', 'creado');
-- Operación DML: modifica registros existentes según las condiciones indicadas.
UPDATE demo_transaccion
SET estado = 'confirmado'
WHERE id = 1;
COMMIT;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT id, descripcion, estado
FROM demo_transaccion
ORDER BY id;
DROP TABLE demo_transaccion;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'ROLLBACK: confirmar una venta de ejemplo y revertirla' AS ejemplo;
BEGIN;
-- Operación de negocio: ejecuta un procedimiento almacenado.
CALL confirmar_venta(1001, 'qr');

SELECT
    pe.id_pedido,
    pe.estado,
    v.id_venta,
    v.medio_pago
FROM pedidos pe
LEFT JOIN ventas v ON v.id_pedido = pe.id_pedido
WHERE pe.id_pedido = 1001;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT id_producto, stock_fisico, stock_reservado, stock_disponible
FROM vista_stock_disponible
WHERE id_producto IN ('CEL-001', 'PAR-001')
ORDER BY id_producto;

ROLLBACK;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Estado persistente despues del ROLLBACK' AS ejemplo;
SELECT
    pe.id_pedido,
    pe.estado,
    EXISTS (SELECT 1 FROM ventas v WHERE v.id_pedido = pe.id_pedido) AS tiene_venta
FROM pedidos pe
WHERE pe.id_pedido = 1001;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT id_producto, stock_fisico, stock_reservado, stock_disponible
FROM vista_stock_disponible
WHERE id_producto IN ('CEL-001', 'PAR-001')
ORDER BY id_producto;

