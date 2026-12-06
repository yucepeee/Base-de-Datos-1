"""Acceso a datos para la tienda web de clientes."""

import json
from typing import Any, Optional, Sequence

from werkzeug.security import check_password_hash, generate_password_hash

from models.db_connector import DatabaseConnector


class WebModel:
    """Consulta el catalogo y registra cuentas y pedidos de la tienda web."""

    @staticmethod
    def list_catalog(search: str = "") -> list[tuple[Any, ...]]:
        """Consulta el catálogo activo y permite filtrar por nombre o código."""
        term = search.strip()
        pattern = f"%{term}%"
        return DatabaseConnector.execute(
            """
            SELECT id_producto, nombre, caracteristicas, precio_bob,
                   stock_disponible, importadora, pagina_origen
            FROM vista_catalogo
            WHERE (%s = '' OR nombre ILIKE %s OR id_producto ILIKE %s)
            ORDER BY nombre;
            """,
            (term, pattern, pattern),
            fetch=True,
        ) or []

    @staticmethod
    def products_for_cart(product_ids: Sequence[str]) -> list[tuple[Any, ...]]:
        """Recupera los productos incluidos en el carrito sin duplicar datos."""
        if not product_ids:
            return []
        return DatabaseConnector.execute(
            """
            SELECT id_producto, nombre, caracteristicas, precio_bob,
                   stock_disponible, importadora, pagina_origen
            FROM vista_catalogo
            WHERE id_producto = ANY(%s)
            ORDER BY nombre;
            """,
            (list(product_ids),),
            fetch=True,
        ) or []

    @staticmethod
    def register_user(
        ci: str,
        name: str,
        phone: str,
        password: str,
    ) -> int:
        """Valida los datos y registra una cuenta con su contraseña cifrada."""
        password_hash = generate_password_hash(password)
        with DatabaseConnector.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO clientes (ci, nombre_cliente, telefono)
                    VALUES (%s, %s, %s);
                    """,
                    (ci.strip(), name.strip(), phone.strip()),
                )
                cursor.execute(
                    """
                    INSERT INTO cuentas_usuario (ci_cliente, password_hash)
                    VALUES (%s, %s)
                    RETURNING id_usuario;
                    """,
                    (ci.strip(), password_hash),
                )
                return int(cursor.fetchone()[0])

    @staticmethod
    def authenticate(ci: str, password: str) -> Optional[tuple[int, str]]:
        """Verifica el CI y la contraseña y devuelve la identidad activa."""
        rows = DatabaseConnector.execute(
            """
            SELECT u.id_usuario, c.nombre_cliente, u.password_hash
            FROM cuentas_usuario u
            JOIN clientes c ON c.ci = u.ci_cliente
            WHERE u.ci_cliente = %s AND u.activo;
            """,
            (ci.strip(),),
            fetch=True,
        ) or []
        if not rows:
            return None
        user_id, name, password_hash = rows[0]
        if not check_password_hash(password_hash, password):
            return None
        return int(user_id), name

    @staticmethod
    def user_name(user_id: int) -> Optional[str]:
        """Obtiene el nombre mostrado para una cuenta activa."""
        rows = DatabaseConnector.execute(
            """
            SELECT c.nombre_cliente
            FROM cuentas_usuario u
            JOIN clientes c ON c.ci = u.ci_cliente
            WHERE u.id_usuario = %s AND u.activo;
            """,
            (user_id,),
            fetch=True,
        ) or []
        return rows[0][0] if rows else None

    @staticmethod
    def create_order(
        user_id: int,
        delivery_type: str,
        recipient: str,
        recipient_phone: Optional[str],
        city: Optional[str],
        zone: Optional[str],
        street: Optional[str],
        reference: Optional[str],
        lines: Sequence[dict[str, Any]],
    ) -> int:
        """Crea un pedido web asociado a la cuenta y reserva sus productos."""
        if not lines:
            raise ValueError("El pedido debe incluir al menos un producto.")
        payload = json.dumps(lines, ensure_ascii=False)
        with DatabaseConnector.connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT ci_cliente
                    FROM cuentas_usuario
                    WHERE id_usuario = %s AND activo
                    FOR UPDATE;
                    """,
                    (user_id,),
                )
                account = cursor.fetchone()
                if not account:
                    raise ValueError("La cuenta no esta activa.")
                ci_cliente = account[0]
                cursor.execute(
                    """
                    CALL crear_pedido(
                        %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb
                    );
                    """,
                    (
                        ci_cliente, delivery_type, recipient, recipient_phone,
                        city, zone, street, reference, payload,
                    ),
                )
                cursor.execute(
                    "SELECT currval(pg_get_serial_sequence('pedidos', 'id_pedido'));"
                )
                return int(cursor.fetchone()[0])

