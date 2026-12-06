-- Validaciones de reserva, protección de inventario y auditoría de precios.
-- Ejecutar después de 02_procedures.sql.

-- Operación PL/pgSQL: crea o reemplaza la función validar_reserva_pedido.
CREATE OR REPLACE FUNCTION validar_reserva_pedido()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_estado VARCHAR(20);
    v_stock_fisico INTEGER;
    v_reservado INTEGER;
BEGIN
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
    SELECT estado INTO v_estado
    FROM pedidos
    WHERE id_pedido = CASE WHEN TG_OP = 'DELETE' THEN OLD.id_pedido ELSE NEW.id_pedido END
    FOR UPDATE;
    IF NOT FOUND OR v_estado <> 'pendiente' THEN
        RAISE EXCEPTION 'Solo se pueden cambiar líneas de pedidos pendientes';
    END IF;
    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    IF TG_OP = 'UPDATE' AND
       (NEW.id_pedido <> OLD.id_pedido OR NEW.id_producto <> OLD.id_producto) THEN
        RAISE EXCEPTION 'No se puede cambiar el pedido o producto de una línea';
    END IF;

-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
    SELECT stock_fisico INTO v_stock_fisico
    FROM productos WHERE id_producto = NEW.id_producto FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Producto inexistente: %', NEW.id_producto;
    END IF;

    IF TG_OP = 'UPDATE' THEN
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
        SELECT COALESCE(SUM(d.cantidad), 0)::INTEGER INTO v_reservado
        FROM detalle_pedido d JOIN pedidos p ON p.id_pedido = d.id_pedido
        WHERE d.id_producto = NEW.id_producto AND p.estado = 'pendiente'
          AND d.id_detalle <> OLD.id_detalle;
    ELSE
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
        SELECT COALESCE(SUM(d.cantidad), 0)::INTEGER INTO v_reservado
        FROM detalle_pedido d JOIN pedidos p ON p.id_pedido = d.id_pedido
        WHERE d.id_producto = NEW.id_producto AND p.estado = 'pendiente';
    END IF;

    IF NEW.cantidad < 1 OR v_reservado + NEW.cantidad > v_stock_fisico THEN
        RAISE EXCEPTION 'No hay suficiente stock disponible del producto %', NEW.id_producto;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_validar_reserva ON detalle_pedido;
-- Operación DDL: crea el disparador trg_validar_reserva para automatizar una validación.
CREATE TRIGGER trg_validar_reserva
BEFORE INSERT OR UPDATE OR DELETE ON detalle_pedido
FOR EACH ROW EXECUTE FUNCTION validar_reserva_pedido();

-- Operación PL/pgSQL: crea o reemplaza la función validar_stock_fisico.
CREATE OR REPLACE FUNCTION validar_stock_fisico()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_reservado INTEGER;
BEGIN
-- Operación de consulta: lee datos y aplica los filtros, vínculos o agregaciones indicados.
    SELECT COALESCE(SUM(d.cantidad), 0)::INTEGER INTO v_reservado
    FROM detalle_pedido d JOIN pedidos p ON p.id_pedido = d.id_pedido
    WHERE d.id_producto = NEW.id_producto AND p.estado = 'pendiente';
    IF NEW.stock_fisico < v_reservado THEN
        RAISE EXCEPTION 'El stock físico no puede ser menor que las unidades reservadas (%)', v_reservado;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_validar_stock_fisico ON productos;
-- Operación DDL: crea el disparador trg_validar_stock_fisico para automatizar una validación.
CREATE TRIGGER trg_validar_stock_fisico
BEFORE UPDATE OF stock_fisico ON productos
FOR EACH ROW EXECUTE FUNCTION validar_stock_fisico();

-- Operación PL/pgSQL: crea o reemplaza la función auditar_cambio_precio.
CREATE OR REPLACE FUNCTION auditar_cambio_precio()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF OLD.precio_bob IS DISTINCT FROM NEW.precio_bob THEN
-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
        INSERT INTO auditoria_precios (
            id_producto, precio_anterior_bob, precio_nuevo_bob, usuario_bd
        ) VALUES (
            OLD.id_producto, OLD.precio_bob, NEW.precio_bob, CURRENT_USER
        );
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_auditar_precio ON productos;
-- Operación DDL: crea el disparador trg_auditar_precio para automatizar una validación.
CREATE TRIGGER trg_auditar_precio
AFTER UPDATE OF precio_bob ON productos
FOR EACH ROW EXECUTE FUNCTION auditar_cambio_precio();