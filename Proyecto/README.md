# Proyecto de Base de Datos: tienda e-commerce

Proyecto académico para una tienda de productos tecnológicos en Bolivia. Los precios se manejan en bolivianos (BOB). El sistema registra productos, clientes, pedidos, ventas, inventario, importadoras, páginas de origen y envíos. No procesa pagos: el operador confirma manualmente el pago recibido en efectivo o por QR.

> Los ejemplos de pacientes y citas del formato original se adaptaron a las entidades de esta tienda.

## Estructura

- `sql/00_create_database.sql`: crea `ecommerce_db` desde una base de mantenimiento.
- `sql/01_schema.sql`: tablas, restricciones, índices y vistas.
- `sql/02_procedures.sql`: procedimientos para crear/cancelar pedidos, confirmar ventas y asignar envíos.
- `sql/03_triggers.sql`: reserva de inventario, protección de stock físico y auditoría de precios.
- `sql/04_seed_data.sql`: datos sintéticos con 50 productos; ejecutar una sola vez.
- `sql/test.sql`: consultas de práctica, joins, agregaciones y transacciones.
- `sql/06_verificacion_fase5.sql`: verificaciones reversibles de vistas, procedimientos y triggers.
- `sql/07_web_accounts.sql`: cuentas para clientes de la tienda web.
- `models/`: conexión PostgreSQL y modelos para operaciones administrativas y web.
- `controllers/app_controller.py`: coordinación entre los modelos y la interfaz administrativa.
- `views/`: aplicación administrativa de escritorio con Tkinter.
- `web/`: catálogo web para clientes, construido con Flet.

## Regla de inventario

`stock_disponible = stock_fisico - unidades en pedidos pendientes`.

Crear un pedido reserva unidades sin cambiar el stock físico. Confirmar manualmente el pago crea una venta, descuenta esas unidades del stock físico y marca el pedido como vendido en la misma transacción. Cancelar un pedido libera la reserva sin modificar el stock físico.

## Preparar PostgreSQL

1. Ejecutar una vez `sql/00_create_database.sql` desde una base de mantenimiento.
2. Conectarse a `ecommerce_db` y ejecutar `sql/01_schema.sql`, `sql/02_procedures.sql` y `sql/03_triggers.sql`, en ese orden.
3. Ejecutar una sola vez `sql/04_seed_data.sql` para cargar los datos de ejemplo.
4. Ejecutar una sola vez `sql/07_web_accounts.sql` para crear las cuentas de clientes de la tienda web.
5. Ejecutar opcionalmente `sql/test.sql` y `sql/06_verificacion_fase5.sql` para las consultas de práctica y verificaciones reversibles.

## Configurar Python

1. Copiar `.env.example` como `.env` en la carpeta raíz.
2. Completar `DB_PASSWORD` con la contraseña local de PostgreSQL. No compartas ni subas `.env`; está excluido de Git.
3. Instalar dependencias desde PowerShell: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.

## Interfaz administrativa

Iniciar desde la carpeta raíz con `.\.venv\Scripts\python.exe main.py`. Incluye Ventas, Inventario, Clientes, Proveedores, Pedidos, Agentes e Información.

## Tienda web

Iniciar desde la carpeta raíz con `.\.venv\Scripts\python.exe -m uvicorn web.flet_app:app --host 127.0.0.1 --port 5000` y abrir `http://127.0.0.1:5000`.

El catálogo y la búsqueda son públicos. Se puede preparar un carrito sin cuenta, pero solo un cliente registrado puede confirmar un pedido. La web registra el pedido como pendiente y PostgreSQL reserva las unidades. El pago se coordina con la tienda y lo confirma el administrador desde su interfaz.








