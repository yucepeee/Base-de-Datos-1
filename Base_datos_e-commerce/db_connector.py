import psycopg2
from psycopg2 import pool

class DatabaseConnector:
    _connection_pool = None

    @classmethod
    def initialize_pool(cls):
        """Inicializa el pool de conexiones a la base de datos ecommerce_bd."""
        if cls._connection_pool is None:
            try:
                # Se configura el pool con un mínimo de 1 y un máximo de 10 conexiones simultáneas
                cls._connection_pool = psycopg2.pool.SimpleConnectionPool(
                    minconn=1,
                    maxconn=10,
                    host="localhost",
                    port="5432",
                    user="postgres",
                    password="1123456789", # Reemplaza con tu contraseña maestra de PostgreSQL
                    database="ecommerce_bd"
                )
                print("Pool de conexiones PostgreSQL inicializado exitosamente.")
            except (Exception, psycopg2.DatabaseError) as e:
                print(f"Error al inicializar el pool de conexiones: {e}")

    @classmethod
    def get_connection(cls):
        """Obtiene una conexión activa del pool."""
        if cls._connection_pool:
            return cls._connection_pool.getconn()
        raise ConnectionError("El pool de conexiones no ha sido inicializado.")

    @classmethod
    def release_connection(cls, connection):
        """Devuelve la conexión al pool para que pueda ser reutilizada."""
        if cls._connection_pool and connection:
            cls._connection_pool.putconn(connection)

    @classmethod
    def execute_query(cls, query, params=None):
        """
        Ejecuta operaciones DQL (SELECT) o DML (INSERT, UPDATE, DELETE) 
        de forma segura utilizando parámetros.
        """
        conn = cls.get_connection()
        result = None
        if conn:
            try:
                # Habilitar autocommit es obligatorio en psycopg2 para ejecutar 
                # procedimientos almacenados que contienen COMMIT internamente.
                conn.autocommit = True 
                
                with conn.cursor() as cursor:
                    cursor.execute(query, params)
                    
                    if query.strip().upper().startswith("SELECT"):
                        result = cursor.fetchall()
            except Exception as e:
                # Si falla, imprimimos en consola y PROPAGAMOS el error a la interfaz (UI)
                print(f"Error ejecutando la consulta: {e}")
                raise e 
            finally:
                # Restauramos la seguridad de la conexión antes de devolverla al pool
                conn.autocommit = False 
                cls.release_connection(conn)
        return result

    @classmethod
    def close_pool(cls):
        """Cierra todas las conexiones al finalizar la aplicación."""
        if cls._connection_pool:
            cls._connection_pool.closeall()
            print("Pool de conexiones cerrado.")