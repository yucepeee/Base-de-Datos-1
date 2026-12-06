"""Implementación Python del proyecto de base de datos."""

import json
from dataclasses import dataclass
from typing import Optional

from models.db_connector import DatabaseConnector


@dataclass(frozen=True)
class OrderLineInput:
    """Representa una línea de pedido con producto y cantidad solicitada."""
    id_producto: str
    cantidad: int


@dataclass(frozen=True)
class OrderSummary:
    """Contiene el resumen de un pedido mostrado al cliente."""
    id_pedido: int
    fecha_pedido: object
    estado: str
    tipo_entrega: str
    nombre_destinatario: str


class OrderModel:
    """Gestiona la creación, cancelación y consulta de pedidos."""

    @staticmethod
    def create(
        ci_cliente: str,
        tipo_entrega: str,
        nombre_destinatario: str,
        telefono_destinatario: Optional[str],
        ciudad: Optional[str],
        zona: Optional[str],
        calle: Optional[str],
        referencia: Optional[str],
        lines: list[OrderLineInput],
    ) -> None:
        """Valida las líneas y ejecuta el procedimiento de creación y reserva del pedido."""
        if not lines:
            raise ValueError("El pedido necesita al menos un producto.")
        if any(line.cantidad <= 0 for line in lines):
            raise ValueError("Las cantidades deben ser mayores que cero.")
        payload = json.dumps([line.__dict__ for line in lines], ensure_ascii=False)
        DatabaseConnector.execute(
            "CALL crear_pedido(%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb);",
            (ci_cliente, tipo_entrega, nombre_destinatario, telefono_destinatario,
             ciudad, zona, calle, referencia, payload),
        )

    @staticmethod
    def cancel(order_id: int) -> None:
        """Solicita al procedimiento SQL la cancelación del pedido indicado."""
        DatabaseConnector.execute("CALL cancelar_pedido(%s);", (order_id,))

    @staticmethod
    def list_for_customer(ci_cliente: str) -> list[OrderSummary]:
        """Consulta y convierte en objetos los pedidos pertenecientes al cliente."""
        rows = DatabaseConnector.execute(
            """
            SELECT id_pedido, fecha_pedido, estado, tipo_entrega, nombre_destinatario
            FROM pedidos WHERE ci_cliente = %s ORDER BY fecha_pedido DESC;
            """,
            (ci_cliente,),
            fetch=True,
        )
        return [OrderSummary(*row) for row in rows]