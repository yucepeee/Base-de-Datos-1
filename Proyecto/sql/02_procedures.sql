-- Operaciones comerciales. Ejecutar después de 01_schema.sql y antes de 03_triggers.sql.

-- Operación PL/pgSQL: crea o reemplaza el procedimiento crear_pedido.
CREATE OR REPLACE PROCEDURE crear_pedido(
    p_ci_cliente VARCHAR,
    p_tipo_entrega VARCHAR,
    p_nombre_destinatario VARCHAR,
    p_telefono_destinatario VARCHAR,
    p_ciudad_entrega VARCHAR,
    p_zona_entrega VARCHAR,
    p_calle_entrega VARCHAR,
    p_referencia_entrega TEXT,
    p_detalles JSONB
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_pedido_id BIGINT;
    v_linea RECORD;
    v_precio NUMERIC(12, 2);
BEGIN
    IF p_detalles IS NULL THEN
        RAISE EXCEPTION 'Los detalles del pedido son obligatorios';
    END IF;
    IF jsonb_typeof(p_detalles) <> 'array' THEN
        RAISE EXCEPTION 'Los detalles del pedido deben enviarse como una lista JSON';
    END IF;
    IF jsonb_array_length(p_detalles) = 0 THEN
        RAISE EXCEPTION 'El pedido debe contener al menos un producto';
    END IF;
    IF p_tipo_entrega IS NULL OR p_tipo_entrega NOT IN ('retiro', 'envio') THEN
        RAISE EXCEPTION 'El tipo de entrega debe ser retiro o envio';
    END IF;

-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
    INSERT INTO pedidos (
        ci_cliente, tipo_entrega, nombre_destinatario, telefono_destinatario,
        ciudad_entrega, zona_entrega, calle_entrega, referencia_entrega
    ) VALUES (
        p_ci_cliente, p_tipo_entrega, p_nombre_destinatario, p_telefono_destinatario,
        p_ciudad_entrega, p_zona_entrega, p_calle_entrega, p_referencia_entrega
    ) RETURNING id_pedido INTO v_pedido_id;

    -- Agregar los productos duplicados y bloquearlos en un orden estable.
    FOR v_linea IN
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
        SELECT item->>'id_producto' AS id_producto,
               SUM((item->>'cantidad')::INTEGER)::INTEGER AS cantidad
        FROM jsonb_array_elements(p_detalles) AS items(item)
        GROUP BY item->>'id_producto'
        ORDER BY item->>'id_producto'
    LOOP
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
        SELECT precio_bob INTO v_precio
        FROM productos
        WHERE id_producto = v_linea.id_producto AND activo
        FOR UPDATE;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Producto inexistente o inactivo: %', v_linea.id_producto;
        END IF;

-- inserta datos sintéticos o iniciales en la tabla destino.
        INSERT INTO detalle_pedido (
            id_pedido, id_producto, cantidad, precio_unitario_bob
        ) VALUES (
            v_pedido_id, v_linea.id_producto, v_linea.cantidad, v_precio
        );
    END LOOP;
END;
$$;

-- Operación PL/pgSQL: crea o reemplaza el procedimiento cancelar_pedido.
CREATE OR REPLACE PROCEDURE cancelar_pedido(p_id_pedido BIGINT)
LANGUAGE plpgsql
AS $$
BEGIN
-- Operación DML: modifica registros existentes según las condiciones indicadas.
    UPDATE pedidos
    SET estado = 'cancelado'
    WHERE id_pedido = p_id_pedido AND estado = 'pendiente';
    IF NOT FOUND THEN
        RAISE EXCEPTION 'El pedido % no existe o ya no está pendiente', p_id_pedido;
    END IF;
    -- La view recalcula la disponibilidad; el inventario físico no se modifica.
END;
$$;

-- Operación PL/pgSQL: crea o reemplaza el procedimiento confirmar_venta.
CREATE OR REPLACE PROCEDURE confirmar_venta(
    p_id_pedido BIGINT,
    p_medio_pago VARCHAR
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_estado VARCHAR(20);
    v_linea RECORD;
BEGIN
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
    SELECT estado INTO v_estado
    FROM pedidos
    WHERE id_pedido = p_id_pedido
    FOR UPDATE;
    IF NOT FOUND OR v_estado <> 'pendiente' THEN
        RAISE EXCEPTION 'El pedido % no existe o no está pendiente', p_id_pedido;
    END IF;
    IF p_medio_pago IS NULL OR p_medio_pago NOT IN ('efectivo', 'qr') THEN
        RAISE EXCEPTION 'El medio de pago debe ser efectivo o qr';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM detalle_pedido WHERE id_pedido = p_id_pedido) THEN
        RAISE EXCEPTION 'El pedido % no tiene productos', p_id_pedido;
    END IF;

    -- Marca el pedido como vendido y actualiza el stock físico de los productos.
-- Operación DML: modifica registros existentes según las condiciones indicadas.
    UPDATE pedidos SET estado = 'vendido' WHERE id_pedido = p_id_pedido;

    FOR v_linea IN
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
        SELECT id_producto, SUM(cantidad)::INTEGER AS cantidad
        FROM detalle_pedido
        WHERE id_pedido = p_id_pedido
        GROUP BY id_producto
        ORDER BY id_producto
    LOOP
-- Operación DML: modifica registros existentes según las condiciones indicadas.
        UPDATE productos
        SET stock_fisico = stock_fisico - v_linea.cantidad
        WHERE id_producto = v_linea.id_producto
          AND stock_fisico >= v_linea.cantidad;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Stock físico insuficiente para %', v_linea.id_producto;
        END IF;
    END LOOP;

-- inserta datos sintéticos o iniciales en la tabla destino.
    INSERT INTO ventas (id_pedido, medio_pago)
    VALUES (p_id_pedido, p_medio_pago);
END;
$$;

-- Operación PL/pgSQL: crea o reemplaza el procedimiento asignar_envio.
CREATE OR REPLACE PROCEDURE asignar_envio(
    p_id_venta BIGINT,
    p_ci_agente VARCHAR,
    p_codigo_seguimiento VARCHAR
)
LANGUAGE plpgsql
AS $$
BEGIN
    IF NOT EXISTS (
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
        SELECT 1 FROM ventas v
        JOIN pedidos p ON p.id_pedido = v.id_pedido
        WHERE v.id_venta = p_id_venta AND p.tipo_entrega = 'envio'
    ) THEN
        RAISE EXCEPTION 'La venta no existe o el pedido no requiere envío';
    END IF;
-- inserta datos sintéticos o iniciales en la tabla destino.
    INSERT INTO envios (id_venta, ci_agente, codigo_seguimiento)
    VALUES (p_id_venta, p_ci_agente, p_codigo_seguimiento);
END;
$$;
