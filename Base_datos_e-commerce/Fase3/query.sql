
-- Ver todos los productos registrados
SELECT * FROM productos;

-- Ver todos los clientes
SELECT * FROM clientes;

-- Ver todas las importadoras
SELECT * FROM importadoras;

-- Ver todas las compras realizadas
SELECT * FROM compras;

-- este script contiene consultas de ejemplo para realizar JOINs entre las tablas de la base de datos
-- los JOINs permiten combinar información de varias tablas en una sola consulta, basándose en relaciones entre ellas.
SELECT 
    p.nombre AS producto,       -- Selecciona el nombre del producto de la tabla productos y lo renombra como "producto"
    p.precio,
    p.caracteristicas,
    p.stock,
    pw.marca AS pagina_origen
FROM productos p
JOIN paginas_web pw ON p.id_pagina = pw.id_pagina; 
-- ON cláusula que especifica la condición de unión entre las tablas productos y paginas_web, utilizando el campo id_pagina como clave foránea.

TRUNCATE TABLE paginas_web, clientes CASCADE; 
-- Elimina todos los registros de las tablas paginas_web y clientes, y también elimina cualquier registro relacionado en otras tablas que tengan claves foráneas hacia estas tablas.

-- DROP = Elimina la tabla y todos sus datos de la base de datos.
DROP TABLE IF EXISTS envios CASCADE;
DROP TABLE IF EXISTS compras CASCADE;
DROP TABLE IF EXISTS productos CASCADE;

CREATE TABLE productos (
    id_producto VARCHAR(50) PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    precio NUMERIC(10,2) NOT NULL,
    caracteristicas TEXT,
    stock INTEGER NOT NULL DEFAULT 0, 
    id_importadora INTEGER NOT NULL,
    id_pagina INTEGER NOT NULL,
    CONSTRAINT chk_precio CHECK (precio > 0),
    CONSTRAINT chk_stock CHECK (stock >= 0),
    CONSTRAINT fk_importadora FOREIGN KEY (id_importadora) 
        REFERENCES importadoras(id_importadora) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_pagina FOREIGN KEY (id_pagina) 
        REFERENCES paginas_web(id_pagina) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE compras (
    id_compra SERIAL PRIMARY KEY,
    id_producto VARCHAR(50) NOT NULL,
    ci_cliente VARCHAR(20) NOT NULL,
    cantidad INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT chk_cantidad CHECK (cantidad >= 1),
    CONSTRAINT fk_producto_compra FOREIGN KEY (id_producto) 
        REFERENCES productos(id_producto) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_cliente_compra FOREIGN KEY (ci_cliente) 
        REFERENCES clientes(ci) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE envios (
    id_envio SERIAL PRIMARY KEY,
    ci_cliente VARCHAR(20) NOT NULL,
    ci_agente VARCHAR(20) NOT NULL,
    codigo_seguimiento VARCHAR(100) NOT NULL,
    CONSTRAINT uq_codigo_seguimiento UNIQUE (codigo_seguimiento),
    CONSTRAINT fk_cliente_envio FOREIGN KEY (ci_cliente) 
        REFERENCES clientes(ci) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_agente_envio FOREIGN KEY (ci_agente) 
        REFERENCES agentes(ci) ON DELETE RESTRICT ON UPDATE CASCADE
);