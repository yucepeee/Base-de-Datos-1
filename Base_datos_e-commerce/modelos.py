from db_connector import DatabaseConnector

class Producto:
    @staticmethod
    def crear(id_producto, nombre, precio, caracteristicas, stock, id_importadora, id_pagina):
        query = """
            INSERT INTO productos (id_producto, nombre, precio, caracteristicas, stock, id_importadora, id_pagina) 
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        DatabaseConnector.execute_query(query, (id_producto, nombre, precio, caracteristicas, stock, id_importadora, id_pagina))

    @staticmethod
    def obtener_todos():
        # Agregamos ORDER BY para que el producto no salte al final tras un UPDATE
        query = "SELECT id_producto, nombre, precio, stock FROM productos ORDER BY id_producto ASC"
        return DatabaseConnector.execute_query(query)

    @staticmethod
    def actualizar_precio(id_producto, nuevo_precio):
        query = "UPDATE productos SET precio = %s WHERE id_producto = %s"
        DatabaseConnector.execute_query(query, (nuevo_precio, id_producto))

    @staticmethod
    def eliminar(id_producto):
        query = "DELETE FROM productos WHERE id_producto = %s"
        DatabaseConnector.execute_query(query, (id_producto,))


class Cliente:
    @staticmethod
    def crear(ci, telefono, nombre_destinatario):
        query = """
            INSERT INTO clientes (ci, telefono, nombre_destinatario) 
            VALUES (%s, %s, %s)
        """
        DatabaseConnector.execute_query(query, (ci, telefono, nombre_destinatario))

    @staticmethod
    def buscar_por_ci(ci):
        query = "SELECT * FROM clientes WHERE ci = %s"
        return DatabaseConnector.execute_query(query, (ci,))

    @staticmethod
    def actualizar_telefono(ci, nuevo_telefono):
        query = "UPDATE clientes SET telefono = %s WHERE ci = %s"
        DatabaseConnector.execute_query(query, (nuevo_telefono, ci))


class Compra:
    @staticmethod
    def registrar(id_producto, ci_cliente, cantidad):
        # Utiliza el procedimiento almacenado que creamos en la Fase 5 para garantizar la transacción
        query = "CALL registrar_compra(%s, %s, %s)"
        DatabaseConnector.execute_query(query, (id_producto, ci_cliente, cantidad))

    @staticmethod
    def historial_por_cliente(ci_cliente):
        query = """
            SELECT c.id_compra, p.nombre, c.cantidad 
            FROM compras c
            JOIN productos p ON c.id_producto = p.id_producto
            WHERE c.ci_cliente = %s
        """
        return DatabaseConnector.execute_query(query, (ci_cliente,))