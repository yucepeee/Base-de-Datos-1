-- Tabla de cuentas para que solo clientes registrados puedan crear pedidos web.
-- El identificador de cliente se conserva en la tabla clientes.
-- La contrasena se almacena como hash generado por Werkzeug, nunca como texto plano.

CREATE TABLE IF NOT EXISTS cuentas_usuario (
    id_usuario BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ci_cliente VARCHAR(20) NOT NULL UNIQUE
        REFERENCES clientes(ci)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    password_hash TEXT NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_registro TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_cuentas_usuario_activo
    ON cuentas_usuario(activo);

