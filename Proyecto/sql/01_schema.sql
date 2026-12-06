-- Esquema PostgreSQL de la tienda de comercio electrónico.
-- Los precios y costos se expresan en bolivianos (BOB).

-- Operación DDL: crea la tabla clientes y define sus reglas estructurales.
CREATE TABLE clientes (
    ci VARCHAR(20) PRIMARY KEY,
    nombre_cliente VARCHAR(150) NOT NULL,
    telefono VARCHAR(30) NOT NULL
);

-- Operación DDL: crea la tabla paginas_web y define sus reglas estructurales.
CREATE TABLE paginas_web (
    id_pagina BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    marca VARCHAR(100) NOT NULL,
    modelo VARCHAR(150),
    url VARCHAR(500) NOT NULL UNIQUE
);

-- Operación DDL: crea la tabla importadoras y define sus reglas estructurales.
CREATE TABLE importadoras (
    id_importadora BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    telefono VARCHAR(30),
    observaciones TEXT
);

-- Operación DDL: crea la tabla modalidades_importacion y define sus reglas estructurales.
CREATE TABLE modalidades_importacion (
    codigo VARCHAR(30) PRIMARY KEY,
    descripcion VARCHAR(150) NOT NULL
);

-- Operación DML: inserta datos sintéticos o iniciales en la tabla destino.
INSERT INTO modalidades_importacion (codigo, descripcion) VALUES
    ('minorista_peso', 'Importación minorista calculada por peso'),
    ('minorista_unidad', 'Importación minorista calculada por unidad'),
    ('mayorista_espacio', 'Importación mayorista por espacio de contenedor');

-- Operación DDL: crea la tabla importadora_modalidad y define sus reglas estructurales.
CREATE TABLE importadora_modalidad (
    id_importadora BIGINT NOT NULL REFERENCES importadoras(id_importadora)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    codigo_modalidad VARCHAR(30) NOT NULL REFERENCES modalidades_importacion(codigo)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    PRIMARY KEY (id_importadora, codigo_modalidad)
);

-- Operación DDL: crea la tabla agentes y define sus reglas estructurales.
CREATE TABLE agentes (
    ci VARCHAR(20) PRIMARY KEY,
    numero INTEGER NOT NULL UNIQUE,
    nombre VARCHAR(150) NOT NULL,
    telefono VARCHAR(30),
    ciudad VARCHAR(100) NOT NULL
);

-- Operación DDL: crea la tabla productos y define sus reglas estructurales.
CREATE TABLE productos (
    id_producto VARCHAR(50) PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    caracteristicas TEXT,
    precio_bob NUMERIC(12, 2) NOT NULL CHECK (precio_bob > 0),
    stock_fisico INTEGER NOT NULL DEFAULT 0 CHECK (stock_fisico >= 0),
    id_importadora BIGINT NOT NULL REFERENCES importadoras(id_importadora)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    modalidad_importacion VARCHAR(30) NOT NULL,
    id_pagina BIGINT NOT NULL REFERENCES paginas_web(id_pagina)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_producto_modalidad_importadora
        FOREIGN KEY (id_importadora, modalidad_importacion)
        REFERENCES importadora_modalidad(id_importadora, codigo_modalidad)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    activo BOOLEAN NOT NULL DEFAULT TRUE
);

-- Operación DDL: crea la tabla pedidos y define sus reglas estructurales.
CREATE TABLE pedidos (
    id_pedido BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ci_cliente VARCHAR(20) NOT NULL REFERENCES clientes(ci)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    fecha_pedido TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR(20) NOT NULL DEFAULT 'pendiente'
        CHECK (estado IN ('pendiente', 'vendido', 'cancelado')),
    tipo_entrega VARCHAR(20) NOT NULL CHECK (tipo_entrega IN ('retiro', 'envio')),
    nombre_destinatario VARCHAR(150) NOT NULL,
    telefono_destinatario VARCHAR(30),
    ciudad_entrega VARCHAR(100),
    zona_entrega VARCHAR(100),
    calle_entrega VARCHAR(150),
    referencia_entrega TEXT,
    CONSTRAINT chk_direccion_envio CHECK (
        tipo_entrega = 'retiro' OR
        (ciudad_entrega IS NOT NULL AND zona_entrega IS NOT NULL AND calle_entrega IS NOT NULL)
    )
);

-- Operación DDL: crea la tabla detalle_pedido y define sus reglas estructurales.
CREATE TABLE detalle_pedido (
    id_detalle BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_pedido BIGINT NOT NULL REFERENCES pedidos(id_pedido)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    id_producto VARCHAR(50) NOT NULL REFERENCES productos(id_producto)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario_bob NUMERIC(12, 2) NOT NULL CHECK (precio_unitario_bob > 0),
    CONSTRAINT uq_producto_por_pedido UNIQUE (id_pedido, id_producto)
);

-- Operación DDL: crea la tabla ventas y define sus reglas estructurales.
CREATE TABLE ventas (
    id_venta BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_pedido BIGINT NOT NULL UNIQUE REFERENCES pedidos(id_pedido)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    fecha_confirmacion TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    medio_pago VARCHAR(20) NOT NULL CHECK (medio_pago IN ('efectivo', 'qr'))
);

-- Operación DDL: crea la tabla envios y define sus reglas estructurales.
CREATE TABLE envios (
    id_envio BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_venta BIGINT NOT NULL UNIQUE REFERENCES ventas(id_venta)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    ci_agente VARCHAR(20) NOT NULL REFERENCES agentes(ci)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    codigo_seguimiento VARCHAR(100) NOT NULL UNIQUE,
    fecha_asignacion TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Operación DDL: crea la tabla auditoria_precios y define sus reglas estructurales.
CREATE TABLE auditoria_precios (
    id_auditoria BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_producto VARCHAR(50) NOT NULL,
    precio_anterior_bob NUMERIC(12, 2) NOT NULL,
    precio_nuevo_bob NUMERIC(12, 2) NOT NULL,
    usuario_bd VARCHAR(100) NOT NULL DEFAULT CURRENT_USER,
    fecha_cambio TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Operación DDL: crea el Índice idx_productos_nombre para mejorar consultas.
CREATE INDEX idx_productos_nombre ON productos(nombre);
-- Operación DDL: crea el Índice idx_productos_importadora para mejorar consultas.
CREATE INDEX idx_productos_importadora ON productos(id_importadora);
-- Operación DDL: crea el Índice idx_productos_pagina para mejorar consultas.
CREATE INDEX idx_productos_pagina ON productos(id_pagina);
-- Operación DDL: crea el Índice idx_pedidos_cliente_fecha para mejorar consultas.
CREATE INDEX idx_pedidos_cliente_fecha ON pedidos(ci_cliente, fecha_pedido DESC);
-- Operación DDL: crea el Índice idx_pedidos_estado para mejorar consultas.
CREATE INDEX idx_pedidos_estado ON pedidos(estado);
-- Operación DDL: crea el Índice idx_detalle_producto para mejorar consultas.
CREATE INDEX idx_detalle_producto ON detalle_pedido(id_producto);
-- Operación DDL: crea el Índice idx_envios_agente para mejorar consultas.
CREATE INDEX idx_envios_agente ON envios(ci_agente);

-- Productos disponibles para la venta, considerando el stock físico y las reservas de pedidos pendientes.

-- Operación DDL: crea o reemplaza la vista vista_stock_disponible para consultas simplificadas.
CREATE OR REPLACE VIEW vista_stock_disponible AS
SELECT
    p.id_producto,
    p.stock_fisico,
    COALESCE(SUM(d.cantidad) FILTER (WHERE pe.estado = 'pendiente'), 0)::INTEGER AS stock_reservado,
    p.stock_fisico - COALESCE(SUM(d.cantidad) FILTER (WHERE pe.estado = 'pendiente'), 0)::INTEGER AS stock_disponible
FROM productos p
LEFT JOIN detalle_pedido d ON d.id_producto = p.id_producto
LEFT JOIN pedidos pe ON pe.id_pedido = d.id_pedido
GROUP BY p.id_producto, p.stock_fisico;

-- Operación DDL: crea o reemplaza la vista vista_catalogo para consultas simplificadas.
CREATE OR REPLACE VIEW vista_catalogo AS
SELECT
    p.id_producto,
    p.nombre,
    p.caracteristicas,
    p.precio_bob,
    s.stock_disponible,
    i.nombre AS importadora,
    w.marca AS pagina_origen
FROM productos p
JOIN vista_stock_disponible s ON s.id_producto = p.id_producto
JOIN importadoras i ON i.id_importadora = p.id_importadora
JOIN paginas_web w ON w.id_pagina = p.id_pagina
WHERE p.activo;

-- Operación DDL: crea o reemplaza la vista vista_ventas para consultas simplificadas.
CREATE OR REPLACE VIEW vista_ventas AS
SELECT
    v.id_venta,
    p.id_pedido,
    p.fecha_pedido,
    v.fecha_confirmacion,
    p.ci_cliente,
    p.nombre_destinatario,
    v.medio_pago,
    SUM(d.cantidad * d.precio_unitario_bob)::NUMERIC(14, 2) AS total_bob
FROM ventas v
JOIN pedidos p ON p.id_pedido = v.id_pedido
JOIN detalle_pedido d ON d.id_pedido = p.id_pedido
GROUP BY v.id_venta, p.id_pedido, p.fecha_pedido, v.fecha_confirmacion,
         p.ci_cliente, p.nombre_destinatario, v.medio_pago;

