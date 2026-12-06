"""Implementacion Python del proyecto de base de datos."""

from models.admin_model import AdminModel
from models.order_model import OrderLineInput, OrderModel
from models.product_model import ProductModel
from models.sale_model import SaleModel


class AppController:
    """Coordina la validacion de operaciones y delega el acceso a datos en los modelos."""

    def __init__(self):
        """Inicializa los datos internos y prepara los componentes de la clase."""
        self.admin = AdminModel()
        self.products = ProductModel()
        self.orders = OrderModel()
        self.sales = SaleModel()

    def search_products(self, text: str = ""):
        """Solicita al modelo el catologo filtrado por el texto indicado."""
        return self.products.list_catalog(text)

    def create_order(self, **order_data):
        """Convierte las líneas recibidas y valida los datos antes de crear el pedido."""
        lines = order_data.pop("lines", [])
        parsed_lines = [
            line if isinstance(line, OrderLineInput) else OrderLineInput(**line)
            for line in lines
        ]
        if not (order_data.get("ci_cliente") or "").strip():
            raise ValueError("El cliente debe tener CI.")
        if not (order_data.get("nombre_destinatario") or "").strip():
            raise ValueError("Indica quien recibira el pedido.")
        if order_data.get("tipo_entrega") == "envio":
            address_fields = ("ciudad", "zona", "calle")
            if any(not (order_data.get(field) or "").strip() for field in address_fields):
                raise ValueError("Completa ciudad, zona y calle para el envio.")
        self.orders.create(lines=parsed_lines, **order_data)

    def cancel_order(self, order_id: int):
        """Solicita al modelo la cancelacion del pedido indicado."""
        self.orders.cancel(order_id)

    def confirm_sale(self, order_id: int, payment_method: str):
        """Solicita al modelo la confirmación de una venta y su medio de pago."""
        self.sales.confirm(order_id, payment_method)

