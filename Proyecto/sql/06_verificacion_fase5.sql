-- Verificaciones reversibles de los objetos avanzados de ecommerce_db.
-- Ejecutar despues de 04_seed_data.sql.
-- Los bloques BEGIN/ROLLBACK evitan dejar cambios de prueba en los datos.

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Vistas: catalogo, disponibilidad y ventas' AS seccion;
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT id_producto, nombre, precio_bob, stock_disponible
FROM vista_catalogo
ORDER BY nombre
LIMIT 5;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT v.id_pedido, p.estado, v.total_bob
FROM vista_ventas v
JOIN pedidos p ON p.id_pedido = v.id_pedido
ORDER BY v.id_pedido;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Procedimiento crear_pedido: crea y reserva dentro de una transaccion reversible' AS seccion;
BEGIN;
-- Operación de negocio: ejecuta un procedimiento almacenado.
CALL crear_pedido(
    '10000001',
    'retiro',
    'Destinatario temporal de prueba',
    '72000999',
    NULL,
    NULL,
    NULL,
    'Registro temporal para verificar crear_pedido.',
    '[{"id_producto":"AUD-001","cantidad":1}]'::JSONB
);
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT p.id_pedido, p.estado, d.id_producto, d.cantidad
FROM pedidos p
JOIN detalle_pedido d ON d.id_pedido = p.id_pedido
WHERE p.nombre_destinatario = 'Destinatario temporal de prueba';
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT id_producto, stock_fisico, stock_reservado, stock_disponible
FROM vista_stock_disponible
WHERE id_producto = 'AUD-001';
ROLLBACK;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Trigger de reserva: rechaza una cantidad superior al stock disponible' AS seccion;
BEGIN;
DO $$
DECLARE
    v_pedido BIGINT;
    v_rechazado BOOLEAN := FALSE;
    v_mensaje TEXT;
BEGIN
-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
    INSERT INTO pedidos (
        ci_cliente, tipo_entrega, nombre_destinatario, telefono_destinatario
    ) VALUES (
        '10000001', 'retiro', 'Prueba temporal de limite de stock', '72000998'
    )
    RETURNING id_pedido INTO v_pedido;

    BEGIN
-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
        INSERT INTO detalle_pedido (
            id_pedido, id_producto, cantidad, precio_unitario_bob
        ) VALUES (v_pedido, 'CEL-001', 999, 1499.00);
    EXCEPTION WHEN OTHERS THEN
        v_rechazado := TRUE;
        GET STACKED DIAGNOSTICS v_mensaje = MESSAGE_TEXT;
    END;

    IF NOT v_rechazado THEN
        RAISE EXCEPTION 'FALLO: el trigger permitio reservar stock insuficiente';
    END IF;
    RAISE NOTICE 'Correcto: el trigger rechazo la reserva. Mensaje: %', v_mensaje;
END;
$$;
ROLLBACK;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Trigger de stock fisico: impide dejar el stock por debajo de reservas' AS seccion;
BEGIN;
DO $$
DECLARE
    v_rechazado BOOLEAN := FALSE;
    v_mensaje TEXT;
BEGIN
    BEGIN
-- Operación DML: modifica registros existentes según las condiciones indicadas.
        UPDATE productos
        SET stock_fisico = 0
        WHERE id_producto = 'CEL-001';
    EXCEPTION WHEN OTHERS THEN
        v_rechazado := TRUE;
        GET STACKED DIAGNOSTICS v_mensaje = MESSAGE_TEXT;
    END;

    IF NOT v_rechazado THEN
        RAISE EXCEPTION 'FALLO: el trigger permitio stock inferior a lo reservado';
    END IF;
    RAISE NOTICE 'Correcto: el trigger protegio las unidades reservadas. Mensaje: %', v_mensaje;
END;
$$;
ROLLBACK;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Trigger de auditoria: registra el cambio dentro de la transaccion' AS seccion;
BEGIN;
-- Operación DML: modifica registros existentes según las condiciones indicadas.
UPDATE productos
SET precio_bob = precio_bob + 1.00
WHERE id_producto = 'CEL-001';
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT id_producto, precio_anterior_bob, precio_nuevo_bob
FROM auditoria_precios
WHERE id_producto = 'CEL-001'
ORDER BY id_auditoria DESC
LIMIT 1;
ROLLBACK;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT 'Estado final: precio original, auditoria sin cambio persistente y reserva intacta' AS seccion;
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
SELECT p.id_producto, p.precio_bob, s.stock_fisico, s.stock_reservado, s.stock_disponible
FROM productos p
JOIN vista_stock_disponible s ON s.id_producto = p.id_producto
WHERE p.id_producto IN ('CEL-001', 'AUD-001')
ORDER BY p.id_producto;


