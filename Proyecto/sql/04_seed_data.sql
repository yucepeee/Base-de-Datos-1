-- Datos de ejemplo para la tienda e-commerce.
-- Ejecutar una sola vez después de 01_schema.sql, 02_procedures.sql y 03_triggers.sql.
-- Contiene datos sintéticos; los CI, teléfonos y códigos no representan personas reales.
-- Precios expresados en bolivianos (BOB).
-- Los pedidos pendientes reservan stock; los vendidos/cancelados se gestionan
-- mediante procedimientos para respetar las reglas y triggers de la base.

BEGIN;

-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO paginas_web (marca, modelo, url) VALUES
    ('Samsung', 'Sitio oficial', 'https://www.samsung.com/bo/'),
    ('Xiaomi', 'Sitio oficial', 'https://www.mi.com/global/'),
    ('Motorola', 'Sitio oficial', 'https://www.motorola.com/'),
    ('JBL', 'Sitio oficial', 'https://www.jbl.com/'),
    ('Sony', 'Sitio oficial', 'https://www.sony.com/'),
    ('Logitech', 'Sitio oficial', 'https://www.logitech.com/'),
    ('HyperX', 'Sitio oficial', 'https://hyperx.com/'),
    ('Anker', 'Sitio oficial', 'https://www.anker.com/'),
    ('Lenovo', 'Sitio oficial', 'https://www.lenovo.com/'),
    ('ASUS', 'Sitio oficial', 'https://www.asus.com/'),
    ('HP', 'Sitio oficial', 'https://www.hp.com/'),
    ('Acer', 'Sitio oficial', 'https://www.acer.com/'),
    ('Dell', 'Sitio oficial', 'https://www.dell.com/'),
    ('MSI', 'Sitio oficial', 'https://www.msi.com/'),
    ('AMD', 'Sitio oficial', 'https://www.amd.com/'),
    ('Intel', 'Sitio oficial', 'https://www.intel.com/'),
    ('Kingston', 'Sitio oficial', 'https://www.kingston.com/'),
    ('Corsair', 'Sitio oficial', 'https://www.corsair.com/'),
    ('Gigabyte', 'Sitio oficial', 'https://www.gigabyte.com/'),
    ('Crucial', 'Sitio oficial', 'https://www.crucial.com/'),
    ('Western Digital', 'Sitio oficial', 'https://www.westerndigital.com/');

-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO importadoras (nombre, telefono, observaciones) VALUES
    ('Importadora Andina', '70000001', 'Registro de ejemplo para compras minoristas.'),
    ('TecnoGlobal Bolivia', '70000002', 'Registro de ejemplo para importación por volumen.'),
    ('PC Componentes Bolivia', '70000003', 'Registro de ejemplo enfocado en componentes.');

-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO importadora_modalidad (id_importadora, codigo_modalidad)
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT i.id_importadora, m.codigo_modalidad
FROM importadoras i
JOIN (VALUES
    ('Importadora Andina', 'minorista_unidad'),
    ('Importadora Andina', 'minorista_peso'),
    ('TecnoGlobal Bolivia', 'mayorista_espacio'),
    ('TecnoGlobal Bolivia', 'minorista_unidad'),
    ('PC Componentes Bolivia', 'mayorista_espacio'),
    ('PC Componentes Bolivia', 'minorista_peso')
) AS m(nombre_importadora, codigo_modalidad)
    ON m.nombre_importadora = i.nombre
ON CONFLICT DO NOTHING;

-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO agentes (ci, numero, nombre, telefono, ciudad) VALUES
    ('90000001', 1, 'Agente de prueba La Paz', '71000001', 'La Paz'),
    ('90000002', 2, 'Agente de prueba Cochabamba', '71000002', 'Cochabamba');

-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO clientes (ci, nombre_cliente, telefono) VALUES
    ('10000001', 'Cliente de prueba Ana Rojas', '72000001'),
    ('10000002', 'Cliente de prueba Luis Flores', '72000002'),
    ('10000003', 'Cliente de prueba Carla Mendoza', '72000003'),
    ('10000004', 'Cliente de prueba Diego Vargas', '72000004'),
    ('10000005', 'Cliente de prueba Sofía Quispe', '72000005');

-- 50 productos: 10 celulares, 10 parlantes, 10 audífonos,
-- 10 laptops y 10 componentes de PC.
-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO productos (
    id_producto, nombre, caracteristicas, precio_bob, stock_fisico,
    id_importadora, modalidad_importacion, id_pagina
)
SELECT
    v.id_producto, v.nombre, v.caracteristicas, v.precio_bob, v.stock_fisico,
    i.id_importadora, v.modalidad_importacion, w.id_pagina
FROM (VALUES
    ('CEL-001', 'Samsung Galaxy A15', '128 GB, 4 GB RAM, pantalla Super AMOLED de 6.5 pulgadas.', 1499.00, 12, 'Importadora Andina', 'minorista_unidad', 'Samsung'),
    ('CEL-002', 'Samsung Galaxy A25 5G', '256 GB, 8 GB RAM, pantalla Super AMOLED de 6.5 pulgadas.', 2299.00, 8, 'TecnoGlobal Bolivia', 'mayorista_espacio', 'Samsung'),
    ('CEL-003', 'Samsung Galaxy A35 5G', '256 GB, 8 GB RAM, cámara principal de 50 MP.', 2899.00, 7, 'PC Componentes Bolivia', 'minorista_peso', 'Samsung'),
    ('CEL-004', 'Samsung Galaxy A55 5G', '256 GB, 8 GB RAM, pantalla Super AMOLED.', 3699.00, 5, 'Importadora Andina', 'minorista_unidad', 'Samsung'),
    ('CEL-005', 'Samsung Galaxy S24 FE', '256 GB, 8 GB RAM, cámara con zoom óptico.', 5899.00, 4, 'TecnoGlobal Bolivia', 'minorista_unidad', 'Samsung'),
    ('CEL-006', 'Xiaomi Redmi Note 13 4G', '256 GB, 8 GB RAM, cámara de 108 MP.', 1799.00, 10, 'PC Componentes Bolivia', 'minorista_peso', 'Xiaomi'),
    ('CEL-007', 'Xiaomi Redmi Note 13 Pro 5G', '256 GB, 8 GB RAM, cámara de 200 MP.', 2999.00, 6, 'Importadora Andina', 'minorista_unidad', 'Xiaomi'),
    ('CEL-008', 'Xiaomi POCO X6 5G', '256 GB, 12 GB RAM, pantalla AMOLED de 120 Hz.', 2799.00, 6, 'TecnoGlobal Bolivia', 'mayorista_espacio', 'Xiaomi'),
    ('CEL-009', 'Xiaomi 13T', '256 GB, 12 GB RAM, cámara Leica.', 4499.00, 3, 'PC Componentes Bolivia', 'minorista_peso', 'Xiaomi'),
    ('CEL-010', 'Motorola Moto G24', '128 GB, 8 GB RAM, batería de 5000 mAh.', 1199.00, 10, 'Importadora Andina', 'minorista_unidad', 'Motorola'),

    ('PAR-001', 'JBL Go 4', 'Parlante Bluetooth portátil, resistencia IP67.', 399.00, 15, 'Importadora Andina', 'minorista_peso', 'JBL'),
    ('PAR-002', 'JBL Clip 5', 'Parlante Bluetooth con mosquetón integrado, IP67.', 549.00, 12, 'TecnoGlobal Bolivia', 'minorista_unidad', 'JBL'),
    ('PAR-003', 'JBL Flip 6', 'Parlante portátil de 30 W, resistente al agua IP67.', 1199.00, 8, 'PC Componentes Bolivia', 'minorista_peso', 'JBL'),
    ('PAR-004', 'JBL Charge 5', 'Parlante Bluetooth con batería externa integrada.', 1699.00, 6, 'Importadora Andina', 'minorista_unidad', 'JBL'),
    ('PAR-005', 'JBL PartyBox Encore Essential', 'Parlante para fiestas con luces y entrada de micrófono.', 2799.00, 3, 'TecnoGlobal Bolivia', 'mayorista_espacio', 'JBL'),
    ('PAR-006', 'Sony SRS-XB100', 'Parlante Bluetooth compacto, resistente al agua.', 499.00, 10, 'PC Componentes Bolivia', 'minorista_peso', 'Sony'),
    ('PAR-007', 'Sony ULT FIELD 1', 'Parlante portátil con refuerzo de graves y resistencia IP67.', 1099.00, 5, 'Importadora Andina', 'minorista_unidad', 'Sony'),
    ('PAR-008', 'Sony ULT FIELD 7', 'Parlante portátil de alta potencia con luces.', 4299.00, 2, 'TecnoGlobal Bolivia', 'minorista_unidad', 'Sony'),
    ('PAR-009', 'Logitech Z207', 'Par de parlantes estéreo Bluetooth para escritorio.', 699.00, 7, 'PC Componentes Bolivia', 'mayorista_espacio', 'Logitech'),
    ('PAR-010', 'Xiaomi Sound Pocket', 'Parlante Bluetooth portátil de 5 W, resistente al agua.', 299.00, 12, 'Importadora Andina', 'minorista_peso', 'Xiaomi'),

    ('AUD-001', 'Sony WH-CH520', 'Audífonos inalámbricos de diadema, hasta 50 horas.', 499.00, 12, 'Importadora Andina', 'minorista_unidad', 'Sony'),
    ('AUD-002', 'JBL Tune 520BT', 'Audífonos Bluetooth de diadema con sonido JBL Pure Bass.', 499.00, 10, 'TecnoGlobal Bolivia', 'minorista_unidad', 'JBL'),
    ('AUD-003', 'JBL Tune 720BT', 'Audífonos inalámbricos de diadema, batería de larga duración.', 899.00, 7, 'PC Componentes Bolivia', 'minorista_peso', 'JBL'),
    ('AUD-004', 'JBL Wave Buds', 'Audífonos TWS intraaurales con estuche de carga.', 599.00, 10, 'Importadora Andina', 'minorista_peso', 'JBL'),
    ('AUD-005', 'JBL Endurance Race', 'Audífonos deportivos TWS con resistencia al agua.', 899.00, 5, 'TecnoGlobal Bolivia', 'mayorista_espacio', 'JBL'),
    ('AUD-006', 'Logitech G435 Lightspeed', 'Audífonos inalámbricos para juegos, ligeros.', 999.00, 6, 'PC Componentes Bolivia', 'mayorista_espacio', 'Logitech'),
    ('AUD-007', 'Logitech H390', 'Audífonos USB con micrófono con cancelación de ruido.', 399.00, 8, 'Importadora Andina', 'minorista_unidad', 'Logitech'),
    ('AUD-008', 'HyperX Cloud Stinger 2', 'Audífonos con cable para juegos y micrófono abatible.', 699.00, 5, 'TecnoGlobal Bolivia', 'minorista_unidad', 'HyperX'),
    ('AUD-009', 'Xiaomi Redmi Buds 5', 'Audífonos TWS con cancelación activa de ruido.', 599.00, 9, 'PC Componentes Bolivia', 'minorista_peso', 'Xiaomi'),
    ('AUD-010', 'Anker Soundcore Q20i', 'Audífonos Bluetooth de diadema con cancelación híbrida.', 699.00, 6, 'Importadora Andina', 'minorista_peso', 'Anker'),

    ('LAP-001', 'Lenovo IdeaPad 1 15', 'Laptop 15.6 pulgadas, Ryzen 5, 8 GB RAM, SSD 512 GB.', 4199.00, 4, 'Importadora Andina', 'minorista_unidad', 'Lenovo'),
    ('LAP-002', 'Lenovo ThinkPad E14', 'Laptop empresarial 14 pulgadas, Core i5, 16 GB RAM.', 7499.00, 3, 'TecnoGlobal Bolivia', 'mayorista_espacio', 'Lenovo'),
    ('LAP-003', 'Lenovo LOQ 15', 'Laptop gaming 15.6 pulgadas, Core i5, RTX 4050.', 9999.00, 2, 'PC Componentes Bolivia', 'minorista_peso', 'Lenovo'),
    ('LAP-004', 'ASUS Vivobook Go 15', 'Laptop 15.6 pulgadas, Ryzen 5, 8 GB RAM, SSD 512 GB.', 4499.00, 4, 'Importadora Andina', 'minorista_unidad', 'ASUS'),
    ('LAP-005', 'ASUS TUF Gaming A15', 'Laptop gaming, Ryzen 7, 16 GB RAM, GeForce RTX 4060.', 12999.00, 2, 'TecnoGlobal Bolivia', 'mayorista_espacio', 'ASUS'),
    ('LAP-006', 'HP 15-fc', 'Laptop 15.6 pulgadas, Ryzen 5, 16 GB RAM, SSD 512 GB.', 4999.00, 3, 'PC Componentes Bolivia', 'minorista_peso', 'HP'),
    ('LAP-007', 'HP Victus 15', 'Laptop gaming, Core i5, 16 GB RAM, GeForce RTX 4050.', 10499.00, 2, 'Importadora Andina', 'minorista_unidad', 'HP'),
    ('LAP-008', 'Acer Aspire 5', 'Laptop 15.6 pulgadas, Core i5, 16 GB RAM, SSD 512 GB.', 5699.00, 3, 'TecnoGlobal Bolivia', 'minorista_unidad', 'Acer'),
    ('LAP-009', 'Dell Inspiron 15', 'Laptop 15.6 pulgadas, Core i5, 8 GB RAM, SSD 512 GB.', 6299.00, 3, 'PC Componentes Bolivia', 'mayorista_espacio', 'Dell'),
    ('LAP-010', 'MSI Thin GF63', 'Laptop gaming, Core i7, 16 GB RAM, GeForce RTX 4050.', 11999.00, 2, 'Importadora Andina', 'minorista_unidad', 'MSI'),

    ('PC-001', 'AMD Ryzen 5 5600', 'Procesador de 6 núcleos y 12 hilos, socket AM4.', 1199.00, 8, 'Importadora Andina', 'minorista_unidad', 'AMD'),
    ('PC-002', 'AMD Ryzen 7 5700X', 'Procesador de 8 núcleos y 16 hilos, socket AM4.', 1899.00, 5, 'TecnoGlobal Bolivia', 'mayorista_espacio', 'AMD'),
    ('PC-003', 'Intel Core i5-12400F', 'Procesador de 6 núcleos, socket LGA1700, sin gráficos integrados.', 1399.00, 7, 'PC Componentes Bolivia', 'minorista_peso', 'Intel'),
    ('PC-004', 'MSI B550M PRO-VDH WIFI', 'Placa madre Micro-ATX AM4 con Wi-Fi integrado.', 1199.00, 5, 'Importadora Andina', 'minorista_unidad', 'MSI'),
    ('PC-005', 'ASUS Prime B760M-A', 'Placa madre Micro-ATX LGA1700 para memoria DDR5.', 1699.00, 4, 'TecnoGlobal Bolivia', 'minorista_unidad', 'ASUS'),
    ('PC-006', 'Kingston Fury Beast 16 GB DDR4', 'Memoria RAM de escritorio, módulo de 16 GB, 3200 MHz.', 399.00, 12, 'PC Componentes Bolivia', 'minorista_peso', 'Kingston'),
    ('PC-007', 'Corsair Vengeance 32 GB DDR5', 'Kit de memoria RAM de 2 x 16 GB, 5600 MHz.', 1199.00, 6, 'Importadora Andina', 'minorista_peso', 'Corsair'),
    ('PC-008', 'Kingston NV2 1 TB', 'Unidad SSD NVMe M.2 PCIe 4.0 de 1 TB.', 699.00, 10, 'TecnoGlobal Bolivia', 'minorista_unidad', 'Kingston'),
    ('PC-009', 'MSI GeForce RTX 4060 Ventus 2X', 'Tarjeta gráfica de 8 GB GDDR6, doble ventilador.', 3699.00, 3, 'PC Componentes Bolivia', 'mayorista_espacio', 'MSI'),
    ('PC-010', 'Gigabyte Radeon RX 7600 Gaming OC', 'Tarjeta gráfica de 8 GB GDDR6 para juegos en 1080p.', 3299.00, 3, 'Importadora Andina', 'minorista_unidad', 'Gigabyte')
) AS v(id_producto, nombre, caracteristicas, precio_bob, stock_fisico,
        nombre_importadora, modalidad_importacion, marca)
JOIN importadoras i ON i.nombre = v.nombre_importadora
JOIN paginas_web w ON w.marca = v.marca;

-- Pedidos de ejemplo: dos pendientes, dos ventas confirmadas y uno cancelado.
-- Se usan IDs fijos para que los ejemplos sean fáciles de seguir; la secuencia
-- se ajusta al final para que los siguientes pedidos continúen con IDs mayores.
-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO pedidos (
    id_pedido, ci_cliente, fecha_pedido, estado, tipo_entrega,
    nombre_destinatario, telefono_destinatario,
    ciudad_entrega, zona_entrega, calle_entrega, referencia_entrega
) OVERRIDING SYSTEM VALUE VALUES
    (1001, '10000001', '2026-11-20 10:00:00-04', 'pendiente', 'envio',
     'Cliente de prueba Ana Rojas', '72000001', 'La Paz', 'Sopocachi', 'Av. 6 de Agosto 123',
     'Entrega de ejemplo a la titular del pedido.'),
    (1002, '10000002', '2026-11-21 11:30:00-04', 'pendiente', 'retiro',
     'Cliente de prueba Luis Flores', '72000002', NULL, NULL, NULL, 'Retiro en persona.'),
    (1003, '10000003', '2026-11-22 15:15:00-04', 'pendiente', 'envio',
     'María Mendoza', '72000030', 'Cochabamba', 'Queru Queru', 'Calle Los Pinos 45',
     'Entrega de ejemplo a un tercero.'),
    (1004, '10000004', '2026-11-23 09:00:00-04', 'pendiente', 'retiro',
     'Cliente de prueba Diego Vargas', '72000004', NULL, NULL, NULL, 'Pedido luego cancelado.'),
    (1005, '10000005', '2026-11-24 13:45:00-04', 'pendiente', 'envio',
     'Cliente de prueba Sofía Quispe', '72000005', 'Santa Cruz', 'Equipetrol', 'Av. San Martín 250',
     'Pedido que permanece pendiente.');

-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO detalle_pedido (id_pedido, id_producto, cantidad, precio_unitario_bob) VALUES
    (1001, 'CEL-001', 2, 1499.00),
    (1001, 'PAR-001', 1, 399.00),
    (1002, 'LAP-002', 1, 7499.00),
    (1002, 'AUD-009', 1, 599.00),
    (1003, 'LAP-005', 1, 12999.00),
    (1003, 'PC-009', 1, 3699.00),
    (1004, 'CEL-002', 1, 2299.00),
    (1005, 'PC-001', 1, 1199.00),
    (1005, 'PC-008', 2, 699.00);

-- Confirmar ventas mediante el procedimiento para actualizar stock y registrar pago.
-- Operación de negocio: ejecuta un procedimiento almacenado.
CALL confirmar_venta(1002, 'efectivo');
-- Operación de negocio: ejecuta un procedimiento almacenado.
CALL confirmar_venta(1003, 'qr');

-- Cancelar el pedido de ejemplo; sus unidades dejan de estar reservadas.
-- Operación de negocio: ejecuta un procedimiento almacenado.
CALL cancelar_pedido(1004);

-- Asignar un agente al pedido vendido que requiere envío.
DO $$
DECLARE
    v_id_venta BIGINT;
BEGIN
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
    SELECT id_venta INTO v_id_venta
    FROM ventas
    WHERE id_pedido = 1003;

-- Operación de negocio: ejecuta un procedimiento almacenado.
    CALL asignar_envio(v_id_venta, '90000002', 'ENV-SEMILLA-1003');
END;
$$;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT setval(
    pg_get_serial_sequence('pedidos', 'id_pedido'),
    (SELECT MAX(id_pedido) FROM pedidos),
    TRUE
);

COMMIT;


