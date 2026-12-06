"""Implementación Python del proyecto de base de datos."""

from dataclasses import dataclass
from decimal import Decimal

from models.db_connector import DatabaseConnector


@dataclass(frozen=True)
class SaleSummary:
    """Representa los datos resumidos de una venta confirmada."""
    id_venta: int
    id_pedido: int
    fecha_confirmacion: object
    ci_cliente: str
    nombre_destinatario: str
    medio_pago: str
    total_bob: Decimal


class SaleModel:
    """Confirma ventas y consulta su información registrada."""

    @staticmethod
    def confirm(order_id: int, payment_method: str) -> None:
        """Valida el medio de pago y confirma la venta mediante el procedimiento SQL."""
        if payment_method not in {"efectivo", "qr"}:
            raise ValueError("El medio de pago debe ser efectivo o qr.")
        DatabaseConnector.execute(
            "CALL confirmar_venta(%s, %s);", (order_id, payment_method)
        )

    @staticmethod
    def list_sales() -> list[SaleSummary]:
        """Consulta las ventas registradas y las convierte en objetos SaleSummary."""
        rows = DatabaseConnector.execute(
            """
            SELECT id_venta, id_pedido, fecha_confirmacion, ci_cliente,
                   nombre_destinatario, medio_pago, total_bob
            FROM vista_ventas ORDER BY fecha_confirmacion DESC;
            """,
            fetch=True,
        )
        return [SaleSummary(*row) for row in rows]