# 💻 FASE 6: Desarrollo de la Interfaz UI, Arquitectura MVC e Integración Final

## 🛒 Proyecto de curso

**Sistema de gestión de un negocio de comercio electrónico**

Proyecto realizado para la materia **Base de Datos 1** de la carrera de Ingeniería Informática de la Universidad Autónoma Gabriel René Moreno (UAGRM).

* **Materia:** Base de Datos 1
* **Registro:** `220000417`
* **Autor:** Gabriel Romulo Arnez Joven
* **Docente:** Ing. Juan Carlos Peinado Pereira

---

## 💻 FASE 6: Desarrollo de la Interfaz UI, Arquitectura MVC e Integración Final

En esta fase se construyó la aplicación gráfica de escritorio y web en Python utilizando el framework **Flet**, conectada a PostgreSQL (`ecommerce_db`) bajo el patrón de arquitectura **Modelo-Vista-Controlador (MVC)** en tres capas para gestionar operaciones CRUD, flujos de pedidos y ventas en tiempo real.

### 1. Arquitectura del Sistema (Patrón MVC / 3 Capas)

* **Capa de Datos (PostgreSQL - carpeta `sql/`):** Almacenamiento relacional en `ecommerce_db` con 12 tablas, vistas (`vista_stock_disponible`, `vista_catalogo`, `vista_ventas`), procedimientos almacenados (`crear_pedido`, `cancelar_pedido`, `confirmar_venta`, `asignar_envio`), triggers de validación/auditoría y cuentas web (`07_web_accounts.sql`).
* **Capa de Modelo (carpeta `models/`):** Encapsula la conexión segura a PostgreSQL y la lógica de acceso a datos mediante consultas parametrizadas para prevenir inyección SQL:
  * **`db_connector.py`:** Gestión de conexiones a PostgreSQL usando variables de entorno (`.env`) y controlador `psycopg2`.
  * **`product_model.py`:** Consulta del catálogo de productos, stock disponible y precios.
  * **`order_model.py`:** Creación y cancelación de pedidos y gestión de detalles.
  * **`sale_model.py`:** Confirmación de ventas, registro de pagos y consulta de historial.
  * **`admin_model.py`:** Administración integral de entidades (clientes, importadoras, páginas web, agentes, productos y auditoría).
  * **`web_model.py`:** Registro, autenticación y gestión de pedidos para clientes en el portal web.
* **Capa de Controlador (carpeta `controllers/`):**
  * **`app_controller.py`:** Intermediario entre las vistas y los modelos; valida entradas de usuario, coordina las operaciones de negocio y captura excepciones de la base de datos para mostrar mensajes claros en la interfaz.
* **Capa de Vista (carpetas `views/` y `web/`):**
  * **`main_view.py` y `forms.py`:** Interfaz gráfica de escritorio ejecutada desde `main.py` con tablas dinámicas, filtros de búsqueda, formularios modales y paneles administrativos.
  * **`web/flet_app.py`:** Aplicación web interactiva construida con Flet que permite a los clientes explorar el catálogo público, registrarse o iniciar sesión, armar su carrito y realizar pedidos en línea.

### 2. Funcionalidades Principales del Sistema

* **Gestión de Catálogo e Inventario:** Visualización en tiempo real del stock físico, unidades reservadas y stock disponible, junto con la edición de precios auditada automáticamente por triggers.
* **Ciclo de Vida de Pedidos y Ventas:** Registro de pedidos en estado pendiente (con reserva automática de stock), cancelación con liberación de inventario y confirmación de venta con pago en efectivo o QR.
* **Logística y Envíos:** Asignación de agentes repartidores y códigos de seguimiento para pedidos con entrega a domicilio, además de soporte para retiro en tienda o entrega a terceros.
* **Doble Modalidad de Acceso (Escritorio y Web):** Interfaz administrativa completa en escritorio (`main.py`) y tienda en línea para clientes (`web/flet_app.py`), compartiendo la misma base de datos transaccional.

### 3. Tecnologías y Librerías Utilizadas

* **Lenguaje:** Python 3
* **Interfaz Gráfica (GUI / Web):** Flet
* **Motor de Base de Datos:** PostgreSQL
* **Conector y Configuración:** `psycopg2` y `python-dotenv` (definidos en `requirements.txt` y `.env.example`)