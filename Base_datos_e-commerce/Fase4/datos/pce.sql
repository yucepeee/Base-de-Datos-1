
TRUNCATE TABLE envios, compras, productos CASCADE;

-- 1. Generar 50 Productos aleatorios únicos
INSERT INTO productos (id_producto, nombre, precio, caracteristicas, stock, id_importadora, id_pagina)
SELECT 
    'PROD-' || i,
    'Articulo ' || i || ' Tech',
    (random() * 500 + 10)::numeric(10,2), 
    'Especificaciones estándar del modelo ' || i,
    floor(random() * 100 + 1)::int, 
    (SELECT id_importadora FROM importadoras ORDER BY random() LIMIT 1),
    (SELECT id_pagina FROM paginas_web ORDER BY random() LIMIT 1)
FROM generate_series(1, 50) AS i;

-- 2. Generar 50 Compras aleatorias 
INSERT INTO compras (id_producto, ci_cliente, cantidad)
SELECT 
    (SELECT id_producto FROM productos ORDER BY random() LIMIT 1),
    (SELECT ci FROM clientes ORDER BY random() LIMIT 1),
    floor(random() * 5 + 1)::int 
FROM generate_series(1, 50);

-- 3. Generar 50 Envíos aleatorios únicos
INSERT INTO envios (ci_cliente, ci_agente, codigo_seguimiento)
SELECT 
    (SELECT ci FROM clientes ORDER BY random() LIMIT 1),
    (SELECT ci FROM agentes ORDER BY random() LIMIT 1),
    'TRK-' || trunc(random() * 999999 + 100000) || '-' || i
FROM generate_series(1, 50) AS i;