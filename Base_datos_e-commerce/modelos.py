from db_connector import DatabaseConnector


class Producto:
    @staticmethod
    def obtener_catalogo(busqueda=""):
        """Obtiene el catálogo completo cruzando importadora y página de origen."""
        query = """
            SELECT 
                p.id_producto,
                p.nombre,
                p.precio,
                p.stock,
                COALESCE(p.caracteristicas, 'Sin especificaciones registradas.'),
                i.nombre AS importadora,
                pw.marca AS pagina_origen
            FROM productos p
            INNER JOIN importadoras i ON p.id_importadora = i.id_importadora
            INNER JOIN paginas_web pw ON p.id_pagina = pw.id_pagina
            WHERE (%s = '' OR LOWER(p.nombre) LIKE LOWER(%s) OR LOWER(p.id_producto) LIKE LOWER(%s))
            ORDER BY p.nombre ASC;
        """
        patron = f"%{busqueda}%"
        return DatabaseConnector.execute_query(query, (busqueda, patron, patron)) or []

    @staticmethod
    def actualizar_precio(id_producto, nuevo_precio):
        """Actualiza el precio y dispara automáticamente trigger_auditoria_precio."""
        query = "UPDATE productos SET precio = %s WHERE id_producto = %s;"
        DatabaseConnector.execute_query(query, (nuevo_precio, id_producto))


class Cliente:
    @staticmethod
    def buscar_por_ci(ci):
        query = "SELECT ci, nombre_destinatario, telefono FROM clientes WHERE ci = %s;"
        res = DatabaseConnector.execute_query(query, (ci,))
        return res[0] if res else None

    @staticmethod
    def registrar(ci, nombre_destinatario, telefono):
        query = """
            INSERT INTO clientes (ci, nombre_destinatario, telefono)
            VALUES (%s, %s, %s);
        """
        DatabaseConnector.execute_query(query, (ci, nombre_destinatario, telefono))


class Compra:
    @staticmethod
    def registrar(id_producto, ci_cliente, cantidad):
        """Llama al procedimiento almacenado registrar_compra (activa trigger_validar_compra)."""
        query = "CALL registrar_compra(%s, %s, %s);"
        DatabaseConnector.execute_query(query, (id_producto, ci_cliente, cantidad))

    @staticmethod
    def historial_por_cliente(ci_cliente):
        query = """
            SELECT c.id_compra, p.nombre, c.cantidad, p.precio, (c.cantidad * p.precio) AS total
            FROM compras c
            INNER JOIN productos p ON c.id_producto = p.id_producto
            WHERE c.ci_cliente = %s
            ORDER BY c.id_compra DESC;
        """
        return DatabaseConnector.execute_query(query, (ci_cliente,)) or []


class Envio:
    @staticmethod
    def asignar(ci_cliente, ci_agente, codigo_seguimiento):
        """Llama al procedimiento almacenado asignar_envio."""
        query = "CALL asignar_envio(%s, %s, %s);"
        DatabaseConnector.execute_query(query, (ci_cliente, ci_agente, codigo_seguimiento))

    @staticmethod
    def obtener_por_cliente(ci_cliente):
        query = """
            SELECT e.id_envio, e.codigo_seguimiento, a.nombre AS agente, a.ciudad
            FROM envios e
            INNER JOIN agentes a ON e.ci_agente = a.ci
            WHERE e.ci_cliente = %s
            ORDER BY e.id_envio DESC;
        """
        return DatabaseConnector.execute_query(query, (ci_cliente,)) or []

    @staticmethod
    def listar_agentes():
        query = "SELECT ci, nombre, ciudad FROM agentes ORDER BY nombre ASC;"
        return DatabaseConnector.execute_query(query) or []


class Reporte:
    @staticmethod
    def productos_mas_vendidos():
        query = """
            SELECT p.nombre, SUM(c.cantidad) AS unidades_vendidas, SUM(c.cantidad * p.precio) AS ingresos
            FROM compras c
            INNER JOIN productos p ON c.id_producto = p.id_producto
            GROUP BY p.nombre
            ORDER BY unidades_vendidas DESC
            LIMIT 15;
        """
        return DatabaseConnector.execute_query(query) or []

    @staticmethod
    def auditoria_precios():
        query = """
            SELECT id_auditoria, id_producto, precio_anterior, precio_nuevo, usuario_db,
                   TO_CHAR(fecha_modificacion, 'YYYY-MM-DD HH24:MI')
            FROM auditoria_precios
            ORDER BY id_auditoria DESC
            LIMIT 20;
        """
        return DatabaseConnector.execute_query(query) or []