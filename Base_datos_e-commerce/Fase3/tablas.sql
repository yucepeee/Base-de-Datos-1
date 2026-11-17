-- 1. CREACIÓN DE TABLAS PRINCIPALES
CREATE TABLE paginas_web (
    id_pagina SERIAL PRIMARY KEY,
    marca VARCHAR(100) NOT NULL,
    modelo VARCHAR(100) NOT NULL,
    rentabilidad_estimada NUMERIC(5,2) NOT NULL DEFAULT 0.00,
    confiabilidad NUMERIC(5,2) NOT NULL DEFAULT 0.00,
    CONSTRAINT chk_rentabilidad CHECK (rentabilidad_estimada >= 0),
    CONSTRAINT chk_confiabilidad CHECK (confiabilidad >= 0)
);

CREATE TABLE importadoras (
    id_importadora SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    tipo VARCHAR(100),
    peso VARCHAR(100),
    unidad VARCHAR(100),
    espacio VARCHAR(100)
);

CREATE TABLE clientes (
    ci VARCHAR(20) PRIMARY KEY,
    telefono VARCHAR(20) NOT NULL,
    nombre_destinatario VARCHAR(150) NOT NULL
);

CREATE TABLE agentes (
    ci VARCHAR(20) PRIMARY KEY,
    numero INTEGER NOT NULL UNIQUE, 
    nombre VARCHAR(150) NOT NULL,
    ciudad VARCHAR(100) NOT NULL,
    calle_barrio VARCHAR(150) NOT NULL
);

-- 2. CREACIÓN DE TABLA DE PRODUCTOS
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

-- 3. CREACIÓN DE TABLAS DE COMPRAS Y ENVIOS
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

-- 4. CREACIÓN DE ÍNDICES (INDEX)
CREATE INDEX idx_producto_nombre ON productos(nombre);
CREATE INDEX idx_compras_cliente ON compras(ci_cliente);
CREATE INDEX idx_envios_seguimiento ON envios(codigo_seguimiento);

