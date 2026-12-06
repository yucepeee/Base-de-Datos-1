"""Implementación Python del proyecto de base de datos."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from models.db_connector import DatabaseConnector


@dataclass(frozen=True)
class Product:
    """Representa los datos principales de un producto del catálogo."""
    id_producto: str
    nombre: str
    precio_bob: Decimal
    stock_disponible: int
    caracteristicas: Optional[str]
    importadora: str
    pagina_origen: str


class ProductModel:
    """Consulta el catálogo de productos disponibles desde PostgreSQL."""

    @staticmethod
    def list_catalog(search: str = "") -> list[Product]:
        """Consulta el catálogo activo y lo convierte en objetos Product."""
        pattern = f"%{search.strip()}%"
        rows = DatabaseConnector.execute(
            """
            SELECT id_producto, nombre, precio_bob, stock_disponible,
                   caracteristicas, importadora, pagina_origen
            FROM vista_catalogo
            WHERE (%s = '' OR nombre ILIKE %s OR id_producto ILIKE %s)
            ORDER BY nombre;
            """,
            (search.strip(), pattern, pattern),
            fetch=True,
        )
        return [Product(*row) for row in rows]