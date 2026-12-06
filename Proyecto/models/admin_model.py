"""Implementación Python del proyecto de base de datos."""

from decimal import Decimal
from typing import Any, Optional, Sequence

from models.db_connector import DatabaseConnector


class AdminModel:
    """Lee y escribe operaciones utilizadas por la interfaz de escritorio administrativa."""

    @staticmethod
    def list_inventory(search: str = "") -> list[tuple[Any, ...]]:
        """Consulta el inventario y aplica una búsqueda opcional por texto."""
        term = search.strip()
        pattern = f"%{term}%"
        return DatabaseConnector.execute(
            """
            SELECT p.id_producto, p.nombre, p.precio_bob, p.stock_fisico,
                   s.stock_reservado, s.stock_disponible, i.nombre,
                   p.modalidad_importacion, w.marca, p.activo
            FROM productos p
            JOIN vista_stock_disponible s ON s.id_producto = p.id_producto
            JOIN importadoras i ON i.id_importadora = p.id_importadora
            JOIN paginas_web w ON w.id_pagina = p.id_pagina
            WHERE (%s = '' OR p.id_producto ILIKE %s OR p.nombre ILIKE %s)
            ORDER BY p.nombre;
            """,
            (term, pattern, pattern),
            fetch=True,
        ) or []

    @staticmethod
    def get_product(product_id: str) -> Optional[tuple[Any, ...]]:
        """Recupera un producto por su código o devuelve None si no existe."""
        rows = DatabaseConnector.execute(
            """
            SELECT id_producto, nombre, caracteristicas, precio_bob, stock_fisico,
                   id_importadora, modalidad_importacion, id_pagina, activo
            FROM productos
            WHERE id_producto = %s;
            """,
            (product_id,),
            fetch=True,
        ) or []
        return rows[0] if rows else None

    @staticmethod
    def list_product_source_options() -> tuple[list[tuple[Any, ...]], list[tuple[Any, ...]]]:
        """Consulta las importadoras, modalidades y páginas disponibles."""
        import_options = DatabaseConnector.execute(
            """
            SELECT i.id_importadora, i.nombre, im.codigo_modalidad
            FROM importadoras i
            JOIN importadora_modalidad im ON im.id_importadora = i.id_importadora
            ORDER BY i.nombre, im.codigo_modalidad;
            """,
            fetch=True,
        ) or []
        page_options = DatabaseConnector.execute(
            """
            SELECT id_pagina, marca, url
            FROM paginas_web
            ORDER BY marca;
            """,
            fetch=True,
        ) or []
        return import_options, page_options

    @staticmethod
    def save_product(
        product_id: str,
        name: str,
        details: Optional[str],
        price: Any,
        physical_stock: Any,
        importer_id: Any,
        import_mode: str,
        page_id: Any,
        original_id: Optional[str] = None,
    ) -> None:
        """Crea o actualiza un producto y normaliza sus datos antes de guardar."""
        values = (
            name.strip(),
            details.strip() or None if details else None,
            Decimal(str(price)),
            int(physical_stock),
            int(importer_id),
            import_mode,
            int(page_id),
        )
        if original_id:
            DatabaseConnector.execute(
                """
                UPDATE productos
                SET nombre = %s, caracteristicas = %s, precio_bob = %s,
                    stock_fisico = %s, id_importadora = %s,
                    modalidad_importacion = %s, id_pagina = %s
                WHERE id_producto = %s;
                """,
                (*values, original_id),
            )
        else:
            DatabaseConnector.execute(
                """
                INSERT INTO productos (
                    id_producto, nombre, caracteristicas, precio_bob, stock_fisico,
                    id_importadora, modalidad_importacion, id_pagina
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                """,
                (product_id.strip(), *values),
            )

    @staticmethod
    def set_product_active(product_id: str, active: bool) -> None:
        """Actualiza el indicador que activa o desactiva un producto."""
        DatabaseConnector.execute(
            "UPDATE productos SET activo = %s WHERE id_producto = %s;",
            (active, product_id),
        )

    @staticmethod
    def list_clients(search: str = "") -> list[tuple[Any, ...]]:
        """Consulta los clientes y permite filtrar por CI o nombre."""
        term = search.strip()
        pattern = f"%{term}%"
        return DatabaseConnector.execute(
            """
            SELECT ci, nombre_cliente, telefono
            FROM clientes
            WHERE (%s = '' OR ci ILIKE %s OR nombre_cliente ILIKE %s)
            ORDER BY nombre_cliente;
            """,
            (term, pattern, pattern),
            fetch=True,
        ) or []

    @staticmethod
    def save_client(
        ci: str,
        name: str,
        phone: str,
        original_ci: Optional[str] = None,
    ) -> None:
        """Crea un cliente nuevo o modifica el registro existente."""
        if original_ci:
            DatabaseConnector.execute(
                """
                UPDATE clientes
                SET ci = %s, nombre_cliente = %s, telefono = %s
                WHERE ci = %s;
                """,
                (ci.strip(), name.strip(), phone.strip(), original_ci),
            )
        else:
            DatabaseConnector.execute(
                """
                INSERT INTO clientes (ci, nombre_cliente, telefono)
                VALUES (%s, %s, %s);
                """,
                (ci.strip(), name.strip(), phone.strip()),
            )

    @staticmethod
    def list_importadoras(search: str = "") -> list[tuple[Any, ...]]:
        """Consulta importadoras y muestra sus modalidades asociadas."""
        term = search.strip()
        pattern = f"%{term}%"
        return DatabaseConnector.execute(
            """
            SELECT i.id_importadora, i.nombre, i.telefono, i.observaciones,
                   COALESCE(STRING_AGG(im.codigo_modalidad, ', ' ORDER BY im.codigo_modalidad), '')
            FROM importadoras i
            LEFT JOIN importadora_modalidad im ON im.id_importadora = i.id_importadora
            WHERE (%s = '' OR i.nombre ILIKE %s)
            GROUP BY i.id_importadora, i.nombre, i.telefono, i.observaciones
            ORDER BY i.nombre;
            """,
            (term, pattern),
            fetch=True,
        ) or []

    @staticmethod
    def get_importadora(importer_id: int) -> Optional[tuple[Any, ...]]:
        """Recupera los datos y modalidades de una importadora."""
        rows = DatabaseConnector.execute(
            """
            SELECT i.id_importadora, i.nombre, i.telefono, i.observaciones,
                   COALESCE(ARRAY_AGG(im.codigo_modalidad)
                       FILTER (WHERE im.codigo_modalidad IS NOT NULL), ARRAY[]::VARCHAR[])
            FROM importadoras i
            LEFT JOIN importadora_modalidad im ON im.id_importadora = i.id_importadora
            WHERE i.id_importadora = %s
            GROUP BY i.id_importadora;
            """,
            (importer_id,),
            fetch=True,
        ) or []
        return rows[0] if rows else None

    @staticmethod
    def save_importadora(
        name: str,
        phone: Optional[str],
        notes: Optional[str],
        modalities: Sequence[str],
        importer_id: Optional[int] = None,
    ) -> None:
        """Valida modalidades y crea o actualiza una importadora con transacción."""
        allowed = {"minorista_peso", "minorista_unidad", "mayorista_espacio"}
        selected = list(dict.fromkeys(modalities))
        if not selected or any(item not in allowed for item in selected):
            raise ValueError("Selecciona al menos una modalidad de importacion.")

        with DatabaseConnector.connection() as connection:
            with connection.cursor() as cursor:
                if importer_id is None:
                    cursor.execute(
                        """
                        INSERT INTO importadoras (nombre, telefono, observaciones)
                        VALUES (%s, %s, %s)
                        RETURNING id_importadora;
                        """,
                        (name.strip(), phone.strip() or None if phone else None,
                         notes.strip() or None if notes else None),
                    )
                    importer_id = cursor.fetchone()[0]
                else:
                    cursor.execute(
                        """
                        UPDATE importadoras
                        SET nombre = %s, telefono = %s, observaciones = %s
                        WHERE id_importadora = %s;
                        """,
                        (name.strip(), phone.strip() or None if phone else None,
                         notes.strip() or None if notes else None, importer_id),
                    )
                    if cursor.rowcount == 0:
                        raise ValueError("La importadora ya no existe.")

                cursor.execute(
                    "DELETE FROM importadora_modalidad WHERE id_importadora = %s;",
                    (importer_id,),
                )
                cursor.executemany(
                    """
                    INSERT INTO importadora_modalidad (id_importadora, codigo_modalidad)
                    VALUES (%s, %s);
                    """,
                    [(importer_id, mode) for mode in selected],
                )

    @staticmethod
    def list_pages(search: str = "") -> list[tuple[Any, ...]]:
        """Consulta las páginas de origen y permite filtrar los resultados."""
        term = search.strip()
        pattern = f"%{term}%"
        return DatabaseConnector.execute(
            """
            SELECT id_pagina, marca, modelo, url
            FROM paginas_web
            WHERE (%s = '' OR marca ILIKE %s OR modelo ILIKE %s OR url ILIKE %s)
            ORDER BY marca, modelo;
            """,
            (term, pattern, pattern, pattern),
            fetch=True,
        ) or []

    @staticmethod
    def save_page(
        brand: str,
        model: Optional[str],
        url: str,
        page_id: Optional[int] = None,
    ) -> None:
        """Crea una página de origen nueva o actualiza una existente."""
        if page_id is None:
            DatabaseConnector.execute(
                """
                INSERT INTO paginas_web (marca, modelo, url)
                VALUES (%s, %s, %s);
                """,
                (brand.strip(), model.strip() or None if model else None, url.strip()),
            )
        else:
            DatabaseConnector.execute(
                """
                UPDATE paginas_web
                SET marca = %s, modelo = %s, url = %s
                WHERE id_pagina = %s;
                """,
                (brand.strip(), model.strip() or None if model else None,
                 url.strip(), page_id),
            )

    @staticmethod
    def list_orders(search: str = "") -> list[tuple[Any, ...]]:
        """Consulta pedidos con cliente, pago, envío y total calculado."""
        term = search.strip()
        pattern = f"%{term}%"
        return DatabaseConnector.execute(
            """
            SELECT p.id_pedido, p.fecha_pedido, p.estado, p.tipo_entrega,
                   c.nombre_cliente, p.nombre_destinatario,
                   COALESCE(SUM(d.cantidad * d.precio_unitario_bob), 0)::NUMERIC(14, 2),
                   COALESCE(v.medio_pago, ''), COALESCE(e.codigo_seguimiento, '')
            FROM pedidos p
            JOIN clientes c ON c.ci = p.ci_cliente
            LEFT JOIN detalle_pedido d ON d.id_pedido = p.id_pedido
            LEFT JOIN ventas v ON v.id_pedido = p.id_pedido
            LEFT JOIN envios e ON e.id_venta = v.id_venta
            WHERE (%s = '' OR p.id_pedido::TEXT ILIKE %s
                   OR c.nombre_cliente ILIKE %s OR p.nombre_destinatario ILIKE %s)
            GROUP BY p.id_pedido, p.fecha_pedido, p.estado, p.tipo_entrega,
                     c.nombre_cliente, p.nombre_destinatario, v.medio_pago,
                     e.codigo_seguimiento
            ORDER BY p.fecha_pedido DESC;
            """,
            (term, pattern, pattern, pattern),
            fetch=True,
        ) or []

    @staticmethod
    def order_details(order_id: int) -> list[tuple[Any, ...]]:
        """Consulta los productos y subtotales asociados a un pedido."""
        return DatabaseConnector.execute(
            """
            SELECT d.id_producto, pr.nombre, d.cantidad, d.precio_unitario_bob,
                   d.cantidad * d.precio_unitario_bob AS subtotal_bob
            FROM detalle_pedido d
            JOIN productos pr ON pr.id_producto = d.id_producto
            WHERE d.id_pedido = %s
            ORDER BY pr.nombre;
            """,
            (order_id,),
            fetch=True,
        ) or []

    @staticmethod
    def list_sales(search: str = "") -> list[tuple[Any, ...]]:
        """Consulta las ventas registradas y las convierte en objetos SaleSummary."""
        term = search.strip()
        pattern = f"%{term}%"
        return DatabaseConnector.execute(
            """
            SELECT id_venta, id_pedido, fecha_confirmacion, ci_cliente,
                   nombre_destinatario, medio_pago, total_bob
            FROM vista_ventas
            WHERE (%s = '' OR id_venta::TEXT ILIKE %s
                   OR id_pedido::TEXT ILIKE %s OR nombre_destinatario ILIKE %s)
            ORDER BY fecha_confirmacion DESC;
            """,
            (term, pattern, pattern, pattern),
            fetch=True,
        ) or []

    @staticmethod
    def list_agents(search: str = "") -> list[tuple[Any, ...]]:
        """Consulta los agentes de envío y permite filtrar los resultados."""
        term = search.strip()
        pattern = f"%{term}%"
        return DatabaseConnector.execute(
            """
            SELECT ci, numero, nombre, telefono, ciudad
            FROM agentes
            WHERE (%s = '' OR ci ILIKE %s OR nombre ILIKE %s OR ciudad ILIKE %s)
            ORDER BY nombre;
            """,
            (term, pattern, pattern, pattern),
            fetch=True,
        ) or []

    @staticmethod
    def save_agent(
        ci: str, number: Any, name: str, phone: Optional[str], city: str,
        original_ci: Optional[str] = None,
    ) -> None:
        """Crea un agente nuevo o actualiza los datos del agente existente."""
        values = (ci.strip(), int(number), name.strip(), phone.strip() or None if phone else None, city.strip())
        if original_ci:
            DatabaseConnector.execute(
                """
                UPDATE agentes
                SET ci = %s, numero = %s, nombre = %s, telefono = %s, ciudad = %s
                WHERE ci = %s;
                """,
                (*values, original_ci),
            )
        else:
            DatabaseConnector.execute(
                """
                INSERT INTO agentes (ci, numero, nombre, telefono, ciudad)
                VALUES (%s, %s, %s, %s, %s);
                """,
                values,
            )

    @staticmethod
    def assign_shipment(order_id: int, agent_ci: str, tracking_code: str) -> None:
        """Valida que exista una venta y ejecuta el procedimiento de asignación de envío."""
        rows = DatabaseConnector.execute(
            "SELECT id_venta FROM ventas WHERE id_pedido = %s;",
            (order_id,),
            fetch=True,
        ) or []
        if not rows:
            raise ValueError("El pedido aun no tiene una venta confirmada.")
        DatabaseConnector.execute(
            "CALL asignar_envio(%s, %s, %s);",
            (rows[0][0], agent_ci, tracking_code.strip()),
        )

    @staticmethod
    def dashboard() -> dict[str, Any]:
        """Obtiene los indicadores generales de productos, clientes, pedidos y ventas."""
        rows = DatabaseConnector.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM productos WHERE activo) AS productos_activos,
                (SELECT COUNT(*) FROM clientes) AS clientes,
                (SELECT COUNT(*) FROM pedidos WHERE estado = 'pendiente') AS pedidos_pendientes,
                (SELECT COUNT(*) FROM ventas) AS ventas,
                COALESCE((SELECT SUM(total_bob) FROM vista_ventas), 0)::NUMERIC(14, 2)
                    AS ingresos_bob;
            """,
            fetch=True,
        ) or []
        return dict(zip(
            ("productos_activos", "clientes", "pedidos_pendientes", "ventas", "ingresos_bob"),
            rows[0] if rows else (0, 0, 0, 0, Decimal("0.00")),
        ))


