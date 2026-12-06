# Base de Datos 1

Repositorio académico de la materia **Base de Datos 1**, correspondiente a la carrera de Ingeniería Informática de la Universidad Autónoma Gabriel René Moreno (UAGRM).

El proyecto desarrolla el diseño e implementación de una base de datos para la gestión de una tienda de comercio electrónico especializada en productos tecnológicos. El trabajo comienza con el análisis del negocio y finaliza con aplicaciones de escritorio y web integradas a PostgreSQL.

## Proyecto desarrollado

La solución implementada permite administrar:

- Productos, precios, stock e importadoras.
- Clientes, cuentas web y datos de contacto.
- Pedidos, reservas de inventario y ventas.
- Pagos en efectivo o por QR.
- Agentes de entrega y códigos de seguimiento.
- Páginas web de origen de los productos.
- Consultas, vistas, procedimientos almacenados y triggers.

### Regla principal de inventario

```text
Stock disponible = stock físico - unidades reservadas en pedidos pendientes
```

Crear un pedido reserva unidades sin modificar el stock físico. Al confirmar el pago, la venta descuenta las unidades reservadas y cambia el pedido a vendido. Cancelar un pedido libera automáticamente la reserva.

## Tecnologías

- **PostgreSQL**: modelado, integridad, vistas, procedimientos y triggers.
- **Python 3**: lógica de aplicación y servicios de datos.
- **Flet**: interfaz web y aplicación de escritorio.
- **psycopg2**: conexión y transacciones con PostgreSQL.
- **python-dotenv**: configuración mediante variables de entorno.
- **Arquitectura MVC**: separación entre modelos, controladores y vistas.

## Contenido del repositorio

| Carpeta | Contenido |
|---|---|
| [Unidad_1](./Unidad_1/) | Entrevista, diagrama Entidad-Relación y diagrama UML. |
| [Unidad_2](./Unidad_2/) | Diseño lógico, normalización y diccionario de datos. |
| [Unidad_3, 4 y 5](./Unidad_3,%204%20y%205/) | Implementación física, poblamiento, consultas y objetos avanzados. |
| [Unidad_6](./Unidad_6/) | Interfaz, arquitectura MVC e integración final. |
| [Proyecto](./Proyecto/) | Aplicación administrativa, tienda web y scripts SQL. |

## Fases académicas

1. **Fase 1 - Análisis y modelo conceptual:** descripción del negocio, entidades, relaciones y diagramas.
2. **Fase 2 - Diseño lógico:** transformación relacional, claves, normalización y diccionario de datos.
3. **Fase 3 - Implementación física:** creación del esquema PostgreSQL y sus restricciones.
4. **Fase 4 - Poblamiento y consultas:** datos sintéticos, joins, agregaciones y transacciones ACID.
5. **Fase 5 - Objetos avanzados:** vistas, procedimientos almacenados y triggers.
6. **Fase 6 - Aplicaciones y integración:** interfaz de escritorio, tienda web y patrón MVC.

## Estructura del proyecto

```text
Proyecto/
├── sql/
│   ├── 00_create_database.sql
│   ├── 01_schema.sql
│   ├── 02_procedures.sql
│   ├── 03_triggers.sql
│   ├── 04_seed_data.sql
│   ├── 06_verificacion_fase5.sql
│   └── 07_web_accounts.sql
├── models/
│   ├── db_connector.py
│   ├── product_model.py
│   ├── order_model.py
│   ├── sale_model.py
│   ├── admin_model.py
│   └── web_model.py
├── controllers/
│   └── app_controller.py
├── views/
│   ├── main_view.py
│   └── forms.py
├── web/
│   └── flet_app.py
├── main.py
└── requirements.txt
```

## Instalación y ejecución

### Requisitos

- PostgreSQL.
- Python 3.
- Entorno virtual de Python.

### 1. Crear la base de datos

Desde una base de mantenimiento, ejecute una sola vez:

```powershell
psql -U postgres -d postgres -f "Proyecto\sql\00_create_database.sql"
```

Después, conectado a `ecommerce_db`, ejecute los scripts en este orden:

```powershell
psql -U postgres -d ecommerce_db -f "Proyecto\sql\01_schema.sql"
psql -U postgres -d ecommerce_db -f "Proyecto\sql\02_procedures.sql"
psql -U postgres -d ecommerce_db -f "Proyecto\sql\03_triggers.sql"
psql -U postgres -d ecommerce_db -f "Proyecto\sql\04_seed_data.sql"
psql -U postgres -d ecommerce_db -f "Proyecto\sql\07_web_accounts.sql"
```

Los scripts `sql/test.sql` y `sql/06_verificacion_fase5.sql` son opcionales para practicar consultas y verificar el comportamiento de las vistas, procedimientos y triggers.

### 2. Configurar Python

Copie el archivo de ejemplo dentro de `Proyecto` y complete los datos de PostgreSQL:

```powershell
Copy-Item "Proyecto\.env.example" "Proyecto\.env"
```

Instale las dependencias:

```powershell
python -m venv Proyecto\.venv
Proyecto\.venv\Scripts\python.exe -m pip install -r Proyecto\requirements.txt
```

No debe compartir ni subir el archivo `.env`; contiene los datos locales de conexión.

### 3. Ejecutar la aplicación de escritorio

Desde la raíz del repositorio:

```powershell
Proyecto\.venv\Scripts\python.exe Proyecto\main.py
```

### 4. Ejecutar la tienda web

Desde la raíz del repositorio:

```powershell
Proyecto\.venv\Scripts\python.exe -m uvicorn Proyecto.web.flet_app:app --host 127.0.0.1 --port 5000
```

Abra `http://127.0.0.1:5000` en el navegador.

> La tienda permite consultar el catálogo sin iniciar sesión. Para confirmar un pedido, el cliente debe registrarse o iniciar sesión. El pago es confirmado por el administrador desde la aplicación de escritorio.

## Objetos avanzados

- **Vistas:** muestran stock disponible, catálogo consolidado e historial de ventas.
- **Procedimientos:** crean y cancelan pedidos, confirman ventas y asignan envíos.
- **Triggers:** protegen el stock físico, validan reservas y auditan cambios de precios.
- **Transacciones:** mantienen consistencia entre pedidos, reservas, ventas e inventario.

## Documentación detallada

- [Diseño conceptual y diagramas](./Unidad_1/README.md)
- [Diseño lógico y normalización](./Unidad_2/README.md)
- [Implementación física y objetos avanzados](./Unidad_3,%204%20y%205/README.md)
- [Interfaz, MVC e integración](./Unidad_6/README.md)
- [Manual técnico del proyecto](./Proyecto/README.md)

## Datos académicos

- **Materia:** Base de Datos 1
- **Carrera:** Ingeniería Informática
- **Universidad:** Universidad Autónoma Gabriel René Moreno
- **Registro:** `220000417`
- **Autor:** Gabriel Romulo Arnez Joven
- **Docente:** Ing. Juan Carlos Peinado Pereira
