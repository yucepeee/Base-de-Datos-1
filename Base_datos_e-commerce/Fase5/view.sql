-- Fase 5 Objetos Avanzados de la Base de Datos(Vistas, Procedimientos y Triggers)

-- Dia 1
-- Catálogo Público de Productos (Vista)
CREATE OR REPLACE VIEW vista_catalogo_publico AS
SELECT 
    p.id_producto,
    p.nombre AS producto,
    p.precio,
    p.stock,
    i.nombre AS importadora,
    pw.marca AS pagina_origen
FROM productos p
JOIN importadoras i ON p.id_importadora = i.id_importadora
JOIN paginas_web pw ON p.id_pagina = pw.id_pagina;

-- Envíos Asignados por Agente
CREATE OR REPLACE VIEW vista_envios_por_agente AS
SELECT
    a.nombre AS agente,
    e.codigo_seguimiento,
    c.nombre_destinatario,
    c.telefono,
    a.ciudad,
    a.calle_barrio
FROM envios e
JOIN agentes a ON e.ci_agente = a.ci
JOIN clientes c ON e.ci_cliente = c.ci;

-- Resumen Financiero de Ventas
CREATE OR REPLACE VIEW vista_resumen_financiero AS
SELECT
co.id_compra,
p.nombre AS producto,
co.cantidad,
(p.precio * co.cantidad) AS total_operacion
FROM compras co
JOIN productos p ON co.id_producto = p.id_producto
JOIN clientes c ON co.ci_cliente = c.ci;

-- ejemplo
SELECT * FROM vista_catalogo_publico WHERE stock > 0;
SELECT * FROM vista_envios_por_agente WHERE agente = 'Carlos Gomez';

-- Dia 2
-- Desarrollo de Funciones y Procedimientos Almacenados

-- Procedimiento: Cancelar Compra y Restaurar Stock
CREATE OR REPLACE PROCEDURE cancelar_compra(p_id_compra INT)
LANGUAGE plpgsql
AS $$
DECLARE
    v_id_producto VARCHAR;
    v_cantidad INT;
BEGIN
    -- Obtener el id_producto y la cantidad de la compra a cancelar
    SELECT id_producto, cantidad INTO v_id_producto, v_cantidad
    FROM compras
    WHERE id_compra = p_id_compra;

    -- Eliminar la compra del historial
    DELETE FROM compras WHERE id_compra = p_id_compra;

    -- Devolver la mercancía al stock del producto correspondiente
    UPDATE productos
    SET stock = stock + v_cantidad
    WHERE id_producto = v_id_producto;

    COMMIT;
END;
$$;

-- Procedimiento: Reasignar Envío a un Nuevo Agente
CREATE OR REPLACE PROCEDURE reasignar_envio(
    p_id_envio INT,
    p_nuevo_ci_agente VARCHAR
)
LANGUAGE plpgsql
AS $$
BEGIN
    -- Actualizar el agente asignado al envío
    UPDATE envios
    SET ci_agente = p_nuevo_ci_agente
    WHERE id_envio = p_id_envio;

    COMMIT;
END;
$$;


-- Dia 3-4 
-- Implementación de Disparadores (CREATE TRIGGER)

-- Auditoria automatica de cambios(Bitácora)
-- Crear la tabla para la bitácora de auditoría
CREATE TABLE auditoria_precios (
    id_auditoria SERIAL PRIMARY KEY,
    id_producto VARCHAR(50),
    precio_anterior FLOAT,
    precio_nuevo FLOAT,
    usuario_db VARCHAR(50),
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Crear la función que ejecutará el Trigger
CREATE OR REPLACE FUNCTION registrar_auditoria_precio()
RETURNS TRIGGER 
LANGUAGE plpgsql
AS $$
BEGIN
    -- Solo registra si el precio realmente cambió
    IF OLD.precio <> NEW.precio THEN
        INSERT INTO auditoria_precios (id_producto, precio_anterior, precio_nuevo, usuario_db)
        VALUES (OLD.id_producto, OLD.precio, NEW.precio, CURRENT_USER);
    END IF;
    RETURN NEW;
END;
$$;

-- Crear el Trigger asociado a la tabla productos
CREATE TRIGGER trigger_auditoria_precio
AFTER UPDATE ON productos
FOR EACH ROW
EXECUTE FUNCTION registrar_auditoria_precio();


-- Validación Avanzada de Reglass de Negocio
-- función de validación
CREATE OR REPLACE FUNCTION validar_stock_disponible()
RETURNS TRIGGER 
LANGUAGE plpgsql
AS $$
DECLARE
    v_stock_actual INT;
BEGIN
    -- Capturar el stock actual del producto que se intenta comprar
    SELECT stock INTO v_stock_actual 
    FROM productos 
    WHERE id_producto = NEW.id_producto;

    -- Validar la regla de negocio: ¿Hay suficiente stock?
    IF NEW.cantidad > v_stock_actual THEN
        -- Si la cantidad supera el stock, bloquea la operación y lanza un mensaje
        RAISE EXCEPTION 'Operación rechazada: Stock insuficiente. Stock actual: %, Solicitado: %', v_stock_actual, NEW.cantidad;
    END IF;

    -- Si todo está en orden, permite que la compra se registre
    RETURN NEW;
END;
$$;

-- Trigger que se dispara ANTES de insertar una compra
CREATE TRIGGER trigger_validar_compra
BEFORE INSERT ON compras
FOR EACH ROW
EXECUTE FUNCTION validar_stock_disponible();



CREATE OR REPLACE PROCEDURE registrar_compra(
    p_id_producto VARCHAR,
    p_ci_cliente VARCHAR,
    p_cantidad INT
)
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO compras (id_producto, ci_cliente, cantidad)
    VALUES (p_id_producto, p_ci_cliente, p_cantidad);

    UPDATE productos 
    SET stock = stock - p_cantidad 
    WHERE id_producto = p_id_producto;

    COMMIT;
END;
$$;

-- Dia 5
-- Prueba de Estres

-- 1. Prueba de Estrés: Trigger de Validación de Stock

-- Intentar comprar 10,000 unidades (asumiendo que el stock real es menor)
-- Recuerda cambiar los IDs por datos reales de tu base
INSERT INTO compras (id_producto, ci_cliente, cantidad) 
VALUES ('PROD-2', '12345678', 10000);

--  Prueba de Auditoría: Trigger de Precio

-- 1. Modificar el precio de un producto
UPDATE productos 
SET precio = 850.50 
WHERE id_producto = 'PROD-001';

-- 2. Verificar que el trigger capturó el cambio en la sombra
SELECT * FROM auditoria_precios;

--  Prueba de Flujo Completo: Procedimientos Almacenados

-- 1. Verifica el stock actual de tu producto
SELECT id_producto, stock FROM productos WHERE id_producto = 'PROD-001';

-- 2. Ejecuta el procedimiento para comprar 5 unidades
SELECT id_producto FROM productos LIMIT 1;
SELECT ci FROM clientes LIMIT 1;
CALL registrar_compra('PROD-2', '6905170', 5);

-- 3. Verifica que el stock haya disminuido exactamente en 5
SELECT id_producto, stock FROM productos WHERE id_producto = 'PROD-001';

-- 4. Busca el ID de la transacción que acabas de generar
SELECT id_compra, cantidad FROM compras ORDER BY id_compra DESC LIMIT 1;

-- 5. Cancela esa compra usando el ID numérico que obtuviste en el paso anterior (ej: 15)
CALL cancelar_compra(15);

-- 6. Verifica que el stock original haya regresado intacto a la tabla
SELECT id_producto, stock FROM productos WHERE id_producto = 'PROD-001';

-- 1. Ver si existe algún procedimiento parecido
SELECT proname, pg_get_function_arguments(oid) 
FROM pg_proc 
WHERE proname LIKE '%envio%';

-- 2. Ver los nombres exactos de las columnas de tu tabla envios
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'envios';

CREATE OR REPLACE PROCEDURE asignar_envio(
    p_ci_cliente VARCHAR,
    p_ci_agente VARCHAR,
    p_codigo_seguimiento VARCHAR
)
LANGUAGE plpgsql
AS $$
BEGIN
    INSERT INTO envios (ci_cliente, ci_agente, codigo_seguimiento)
    VALUES (p_ci_cliente, p_ci_agente, p_codigo_seguimiento);
    
    COMMIT;
END;
$$;