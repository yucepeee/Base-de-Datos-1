-- Active: 1792851341363@@127.0.0.1@5432@ecommerce_bd
-- Semana 4 Dia 2
-- WHERE
-- Buscar productos que cuesten más de 50.00 y que tengan unidades disponibles en stock
SELECT nombre, precio, stock
FROM productos
WHERE precio > 50.00 AND stock > 0;

-- Buscar clientes cuyo nombre empiece con la letra 'M' (Usando el comodín % con LIKE)
SELECT ci, nombre_destinatario, telefono
FROM clientes
WHERE nombre_destinatario LIKE 'M%';

-- Buscar importadoras que sean exclusivamente 'Mayorista'
SELECT nombre, espacio
FROM importadoras
WHERE tipo = 'Mayorista';


-- ORDER BY  

-- Mostrar las páginas web ordenadas desde la más confiable hasta la menos confiable
SELECT marca, modelo, confiabilidad
FROM paginas_web
ORDER BY confiabilidad DESC;

-- Mostrar el catálogo completo de productos ordenado alfabéticamente por su nombre
SELECT id_producto, nombre, precio
FROM productos
ORDER BY nombre ASC;

-- Mostrar top 5 de productos mas vendidos (asumiendo que tenemos una tabla de ventas o compras)
SELECT p.nombre, SUM(c.cantidad) AS total_vendido
FROM compras c
JOIN productos p ON c.id_producto = p.id_producto
GROUP BY p.nombre
ORDER BY total_vendido DESC
LIMIT 5;

-- LIMIT/OFFSET

-- Obtener el "Top 5" de los productos más caros de tu e-commerce
SELECT nombre, precio
FROM productos
ORDER BY precio DESC
LIMIT 5;

-- Simular la "Página 2" del catálogo (asumiendo que mostramos 5 productos por página)
-- OFFSET 5 le dice: "Sáltate los primeros 5" y LIMIT 5 le dice: "Muéstrame los siguientes 5"
SELECT id_producto, nombre, precio
FROM productos
ORDER BY nombre ASC
LIMIT 5 OFFSET 5;

-- Simular la "Página 3" del catálogo
SELECT id_producto, nombre, precio
FROM productos
ORDER BY nombre ASC
LIMIT 5 OFFSET 10;

-- Semana 4 Dia3

-- INNER JOIN
-- Mostrar todos los productos junto con la información de su importadora y la página web de origen
SELECT 
    p.nombre AS producto,
    p.precio,
    p.stock,
    i.nombre AS importadora,
    pw.marca AS pagina_origen
FROM productos p
INNER JOIN importadoras i ON p.id_importadora = i.id_importadora
INNER JOIN paginas_web pw ON p.id_pagina = pw.id_pagina;

-- LEFT JOIN
-- Mostrar todos los clientes y las compras que hayan realizado, incluso si no hay compras asociadas a un cliente
SELECT 
    c.ci,
    c.nombre_destinatario,
    c.telefono,
    co.id_producto,
    co.cantidad
FROM clientes c
LEFT JOIN compras co ON c.ci = co.ci_cliente;

-- RIGHT JOIN
-- Mostrar todos los agentes y los envíos que hayan realizado, incluso si no hay envíos asociados a un agente
SELECT 
    e.id_envio,
    e.codigo_seguimiento,
    a.nombre AS nombre_agente,
    a.ciudad
FROM envios e
RIGHT JOIN agentes a ON e.ci_agente = a.ci;

-- FULL OUTER JOIN
-- Mostrar todos los productos y todas las compras, incluso si no hay coincidencias entre ellos
SELECT 
    p.id_producto,
    p.nombre AS producto,
    p.stock,
    co.id_compra,
    co.cantidad,
    co.ci_cliente
FROM productos p
FULL OUTER JOIN compras co ON p.id_producto = co.id_producto;

-- Semana 4 Dia 4

-- Funciones basicas de agregación y agrupamiento COUNT y SUM

-- Contar el total de clientes registrados
SELECT COUNT(ci) AS total_clientes FROM clientes;

-- Sumar todo el stock disponible en el inventario de productos
SELECT SUM(stock) AS stock_total FROM productos;


-- Conteo por categorias GROUP BY con COUNT

-- Cantidad de productos que provee cada importadora
SELECT 
    i.nombre AS importadora,
    COUNT(p.id_producto) AS cantidad_productos
FROM productos p
JOIN importadoras i ON p.id_importadora = i.id_importadora
GROUP BY i.nombre;

-- Promedios agrupados GROUP BY con AVG

-- Precio promedio de los productos según su página web de origen
SELECT 
    pw.marca AS pagina_origen,
    AVG(p.precio) AS precio_promedio
FROM productos p
JOIN paginas_web pw ON p.id_pagina = pw.id_pagina
GROUP BY pw.marca;

-- Sumatorias transaccionales GROUP BY con SUM

-- Total de unidades vendidas por cada producto
SELECT 
    p.nombre AS producto,
    SUM(c.cantidad) AS unidades_vendidas
FROM compras c
JOIN productos p ON c.id_producto = p.id_producto
GROUP BY p.nombre;

-- Filtrado de agrupacciones HAVING

-- Identificar productos "estrella" que hayan vendido más de 10 unidades en total
SELECT 
    p.nombre AS producto,
    SUM(c.cantidad) AS total_vendido
FROM compras c
JOIN productos p ON c.id_producto = p.id_producto
GROUP BY p.nombre
HAVING SUM(c.cantidad) > 10;

-- Semana 4 Dia 5

BEGIN;

-- 1. Registrar la transacción de compra
INSERT INTO compras (id_producto, ci_cliente, cantidad) 
VALUES ('PROD-001', '12345678', 2);

-- 2. Descontar el inventario
UPDATE productos 
SET stock = stock - 2      
WHERE id_producto = 'PROD-1';

COMMIT;

ROLLBACK;

SELECT id_producto, stock FROM productos LIMIT 1;
SELECT ci FROM clientes LIMIT 1;

INSERT INTO compras (id_producto, ci_cliente, cantidad) 
VALUES ('PROD-1', '6905170', 2);

-- 2. Descontar el inventario
UPDATE productos 
SET stock = stock - 2 
WHERE id_producto = 'PROD-1';

COMMIT;