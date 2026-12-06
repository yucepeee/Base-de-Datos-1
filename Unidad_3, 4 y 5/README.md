# 🏗️ FASES 3, 4 y 5: Implementación Física, Poblamiento, Consultas y Objetos Avanzados

## 🛒 Proyecto de curso

**Sistema de gestión de un negocio de comercio electrónico**

Proyecto realizado para la materia **Base de Datos 1** de la carrera de Ingeniería Informática de la Universidad Autónoma Gabriel René Moreno (UAGRM).

* **Materia:** Base de Datos 1
* **Registro:** `220000417`
* **Autor:** Gabriel Romulo Arnez Joven
* **Docente:** Ing. Juan Carlos Peinado Pereira

---

## 🏗️ FASE 3: Implementación DDL (Creación del Esquema Físico)

En esta fase, el diseño lógico se tradujo a scripts SQL ejecutables en **PostgreSQL**. Se aplicaron reglas estrictas de integridad y optimización para asegurar la robustez de la base de datos:

* **Tipos de Datos Físicos:** Se optimizó el almacenamiento utilizando tipos específicos como `SERIAL` (para identificadores autoincrementales), `VARCHAR` (textos cortos), `TEXT` (textos largos), `NUMERIC` (valores monetarios) e `INTEGER` (cantidades numéricas).
* **Restricciones de Integridad:** Se implementaron `PRIMARY KEY` para identificar registros, `NOT NULL` para evitar datos vacíos, `DEFAULT` para asignar valores iniciales automáticos y `CHECK` para aplicar lógicas de negocio (por ejemplo, evitar precios o cantidades de stock negativos o nulos).
* **Integridad Referencial (Foreign Keys):** Se conectaron las tablas dependientes usando `FOREIGN KEY` con cláusulas de reacción como `ON UPDATE CASCADE` (para propagar cambios de ID) y `ON DELETE RESTRICT` (para proteger el historial de compras y envíos).
* **Optimización con Índices:** Se aplicaron comandos `CREATE INDEX` en columnas clave para acelerar búsquedas frecuentes en el catálogo sin requerir lecturas secuenciales completas de las tablas.

---

## 📈 FASE 4: Poblamiento (DML), Consultas y Transacciones

### 1. Poblamiento Sintético y Consultas Multitabla

Se generó un dataset de **50 registros por tabla** para someter el sistema a pruebas de carga y consulta. Las sentencias DQL se diseñaron ocultando los identificadores técnicos para el usuario final mediante composiciones:

* **`INNER JOIN`:** Para mostrar un catálogo limpio cruzando productos con sus respectivas importadoras y páginas de origen.
* **`LEFT JOIN` / `RIGHT JOIN`:** Para auditar la actividad cruzada, como listar a todos los clientes (hayan comprado o no) o verificar agentes libres sin envíos asignados.
* **`FULL OUTER JOIN`:** Para obtener el panorama absoluto del inventario contrastando los productos en stock frente a las compras realizadas.

### 2. Consultas de Agregación y Agrupación

Se diseñaron reportes estadísticos para apoyar la toma de decisiones del negocio:

* Conteo (`COUNT`) y sumatorias (`SUM`) para calcular totales de stock disponible y volumen de clientes.
* Uso de `GROUP BY` combinado con `AVG` para obtener promedios (por ejemplo, precio promedio por página web de origen) o `SUM` para el volumen de ventas por categoría.
* Filtros post-agrupación mediante `HAVING` para identificar *"productos estrella"* basándose en el volumen total vendido.

### 3. Operaciones Transaccionales (ACID)

Se implementaron bloques de control transaccional usando `BEGIN`, `COMMIT` y `ROLLBACK`, permitiendo ejecutar operaciones compuestas de forma segura y atómica:

* **Ejemplo de negocio:** Al registrar una nueva venta en la tabla `compras`, la transacción descuenta automáticamente la misma cantidad del inventario en la tabla `productos`. Si el motor detecta una inconsistencia (como intentar reducir el stock por debajo de cero o violar una restricción `CHECK`), toda la operación se revierte mediante un `ROLLBACK`, protegiendo la integridad de los datos.

---

## ⚡ FASE 5: Objetos Avanzados de la Base de Datos (Vistas, Procedimientos y Triggers)

En esta fase se encapsuló la lógica de negocio directamente en PostgreSQL (`ecommerce_db`) para automatizar validaciones, auditar cambios y proteger la integridad del inventario mediante la regla: **Stock disponible = stock físico − unidades reservadas en pedidos pendientes**.

### 1. Vistas (`CREATE VIEW` - `sql/01_schema.sql`)

Una vista es una consulta almacenada en la base de datos que actúa como una tabla virtual, simplificando el acceso a datos complejos sin duplicar información. Se implementaron tres vistas principales:

- **`vista_stock_disponible`:** Calcula el stock físico, las unidades reservadas en pedidos pendientes y el stock disponible real para la venta.
- **`vista_catalogo`:** Consolida los productos activos junto con su precio, stock disponible real y los datos de su página web e importadora de origen.
- **`vista_ventas`:** Presenta el historial de ventas confirmadas con su monto total, fecha y medio de pago utilizado.

### 2. Procedimientos Almacenados (`CREATE PROCEDURE` - `sql/02_procedures.sql`)

Los procedimientos almacenados encapsulan secuencias de operaciones y lógica transaccional que se ejecutan explícitamente mediante la instrucción `CALL`. Se crearon cuatro procedimientos esenciales:

- **`crear_pedido`:** Valida y registra un nuevo pedido junto con sus productos en `detalle_pedido`, guardando el precio vigente. El pedido queda en estado pendiente y reserva las unidades solicitadas sin generar aún una venta.
- **`cancelar_pedido`:** Cancela un pedido que se encuentra en estado pendiente, liberando automáticamente las unidades que estaban reservadas.
- **`confirmar_venta`:** Se ejecuta al confirmar el pago (en efectivo o por QR). Cambia el estado del pedido a vendido, descuenta las unidades del stock físico y registra la venta de forma atómica.
- **`asignar_envio`:** Registra el agente responsable y el código de seguimiento para las ventas confirmadas que requieren entrega a domicilio.

### 3. Disparadores / Triggers (`CREATE TRIGGER` - `sql/03_triggers.sql`)

Los disparadores son funciones que se ejecutan automáticamente en respuesta a eventos de inserción, actualización o eliminación en las tablas, asegurando la consistencia de las reglas de negocio. Se implementaron tres disparadores:

- **`trg_validar_reserva`:** Impide agregar o incrementar productos en `detalle_pedido` si el pedido no está en estado pendiente o si no existe suficiente stock disponible.
- **`trg_validar_stock_fisico`:** Impide actualizar o reducir el stock físico de un producto por debajo de la cantidad de unidades ya reservadas en pedidos pendientes.
- **`trg_auditar_precio`:** Registra automáticamente en una tabla de auditoría el precio anterior, el nuevo precio y la fecha cada vez que se modifica el precio de un producto.

### 4. Verificación y Pruebas (`sql/06_verificacion_fase5.sql`)

Se desarrolló un script de verificación integral que comprueba el comportamiento de las vistas, procedimientos y triggers utilizando bloques transaccionales con `ROLLBACK`, permitiendo validar escenarios de éxito y rechazo de reglas de negocio sin alterar los datos reales de la base de datos.