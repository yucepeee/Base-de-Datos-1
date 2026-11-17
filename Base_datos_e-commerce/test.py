from db_connector import DatabaseConnector
from modelos import Producto, Cliente, Compra

# 1. Inicializar la conexión al arrancar la app
DatabaseConnector.initialize_pool()

# 2. Consulta segura (DQL) con parámetros
id_buscado = 'PROD-001'
query = "SELECT nombre, precio, stock FROM productos WHERE id_producto = %s"
producto = DatabaseConnector.execute_query(query, (id_buscado,))
print(producto)

cliente = Cliente.buscar_por_ci('12345678')  # Ejemplo de búsqueda de cliente por CI
print(cliente)