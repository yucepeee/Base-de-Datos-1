# 📚 Unidad 1: Entrevista, Diagrama E-R y Diagrama UML

## 🛒 Proyecto de curso

**Sistema de gestión de un negocio de comercio electrónico**

Proyecto realizado para la materia **Base de Datos 1** de la carrera de Ingeniería Informática de la Universidad Autónoma Gabriel René Moreno (UAGRM).

* **Materia:** Base de Datos 1

* **Registro:** 220000417

* **Autor:** Gabriel Romulo Arnez Joven

* **Docente:** Ing. Juan Carlos Peinado Pereira

## 1. 🏪 Descripción del negocio

Se desea diseñar una base de datos para la venta en línea de productos tecnológicos. El cliente necesita mejorar la administración de los productos que compra a través de páginas web y organizar la gestión de su negocio.

Desde la página web, los clientes podrán consultar un catálogo de productos disponibles y comprar uno o varios artículos. Los productos podrán ser recogidos por el cliente o entregados mediante un envío. El objetivo es permitir el crecimiento del negocio, pasando de vendedor minorista a mayorista y ofreciendo sus productos a nivel nacional.

El cliente depende de importadoras privadas para traer sus productos, por lo que la base de datos debe contemplar las modalidades de trabajo de cada importadora:

* **Minorista por peso:** productos pequeños transportados según su peso.

* **Minorista por unidad:** productos medianos, como laptops, o productos más grandes transportados por unidad.

* **Mayorista por espacio:** compra de un espacio dentro de un contenedor. En esta modalidad se puede traer todo lo que entre en el espacio contratado, sin tomar en cuenta la cantidad de productos.

## 2. 🎯 Objetivo de la base de datos

Diseñar una base de datos que permita:

* Registrar los productos disponibles y sus características.

* Organizar el catálogo de productos publicado en las páginas web.

* Mantener la información de los clientes y sus datos de contacto.

* Registrar las importadoras que proveen los productos.

* Identificar la modalidad de importación utilizada: peso, unidad o espacio dentro de un contenedor.

* Gestionar las compras realizadas por los clientes.

* Registrar los datos del agente responsable de cada envío.

* Monitorear el stock disponible de cada producto y su disponibilidad para la venta.

## 3. 🧩 Entidades y atributos

### 📦 Producto

Representa cada artículo tecnológico que el negocio compra y ofrece para la venta.

* **ID**: identificador del producto.

* **Nombre**: nombre o modelo del producto.

* **Precio**: precio unitario de venta.

* **Características**: especificaciones principales del producto.

* **Stock**: cantidad disponible para la venta.

### 👤 Cliente

Representa a la persona que consulta y compra uno o varios productos.

* **C.I.**: documento de identidad del cliente.

* **Teléfono**: número de contacto.

* **Nombre del destinatario**: nombre de la persona que recibirá el pedido.

### 🌐 Páginas Web

Representa el medio digital utilizado para publicar y ofrecer los productos.

* **Marca**: marca comercial asociada.

* **Modelo**: modelo o variante de gestión en la web.

* **Rentabilidad Estimada**: porcentaje o valor de rentabilidad proyectada.

* **Confiabilidad**: índice de confiabilidad de la fuente.

### 🚚 Importadora

Representa a la empresa privada que provee los productos al negocio.

La importación puede realizarse bajo las siguientes modalidades:

* **Minorista por peso**: transporte de productos pequeños según su peso.

* **Minorista por unidad**: transporte de productos medianos o grandes por unidad.

* **Mayorista por espacio**: contratación de un espacio dentro de un contenedor, sin considerar la cantidad de productos que entren en él.

### 🧑‍💼 Agente

Representa a la persona encargada de realizar o gestionar la entrega de un pedido.

* **C.I.**: documento de identidad del agente.

* **Número**: identificador del agente.

* **Nombre**: nombre del agente.

* **Ciudad**: ciudad donde se realiza la entrega.

* **Calle/Barrio**: ubicación del domicilio o punto de entrega.

### 🧾 Compra

Representa la compra de un producto realizada por ekl cliente e incluye la cantidad adquirida.

### 🚚 Envío

Representa la entrega solicitada por un cliente e incluye el código de seguimiento.

## 4. 🔗 Relaciones

### 📥 Provee

Relaciona una `Importadora` con los `Productos` que suministra. Una importadora puede proveer varios productos y un producto puede ser provisto por varias importadoras, de acuerdo con la cardinalidad **N:M** del diagrama E-R. En el diagrama UML, `Minorista` y `Mayorista` especializan a `Importadora`.

### 🌐 Origen web

Relaciona una `Página Web` con los `Productos` que se originan en ella. Una página web puede ser el origen de varios productos, mientras que cada producto se origina en una sola página web; por tanto, la relación tiene cardinalidad **1:N**.

### 🛍️ Compra

Relaciona un `Cliente` con los `Productos` que adquiere. Un cliente puede realizar varias compras y un producto puede formar parte de las compras de varios clientes. La clase `Compra` registra la cantidad adquirida y representa esta relación **N:M**.

### 📦 Envío

Relaciona al `Cliente` con el `Agente` que gestiona la entrega. Un cliente puede recibir varios envíos y un agente puede encargarse de envíos para varios clientes. La clase `Envio` registra los datos de seguimiento y la relación se representa con cardinalidad **N:M** en el diagrama E-R.



## 5. 📋 Reglas del negocio

1. Cada producto debe contar con un identificador único, un nombre o modelo y una cantidad disponible en stock.
2. Los productos deben publicarse en un catálogo accesible desde las páginas web del negocio.
3. Un cliente puede comprar uno o varios productos y cada compra debe registrar la cantidad adquirida.
4. Una importadora puede proveer uno o varios productos.
5. La importación puede gestionarse por peso, por unidad o por espacio dentro de un contenedor.
6. Los pedidos pueden ser recogidos por el cliente o entregados mediante envío.
7. Para realizar un envío se deben registrar los datos del destinatario, la ubicación de entrega y el código de seguimiento.
8. El agente debe identificarse mediante su número, nombre y documento de identidad.

## 6. 🗺️ Diagramas del sistema

### Diagrama entidad-relación

El diagrama E-R muestra las entidades, atributos, relaciones y cardinalidades identificadas durante el análisis del negocio:

![Diagrama entidad-relación](assets/Diagrama%20E-R-cortado.png)

### Diagrama UML

El diagrama UML representa las clases principales del sistema, sus atributos, operaciones y algunas relaciones de especialización y asociación:

![Diagrama UML](assets/Diagrama%20UML.drawio.png)

## 📐 FASE 2: Diseño Lógico y Normalización

### 1. Normalización de Tablas (1FN, 2FN, 3FN)

A continuación, se demuestra el proceso de normalización aplicado al esquema relacional derivado del diagrama E-R, garantizando la integridad de los datos y la eliminación de redundancias.

| Tabla | 1FN (Atomicidad) | 2FN (Dependencia Total) | 3FN (Sin Dependencia Transitiva) | Justificación de Normalización |
| :--- | :---: | :---: | :---: | :--- |
| **`paginas_web`** | ✔️ | ✔️ | ✔️ | Todos los atributos (marca, modelo) son atómicos. PK simple (`id_pagina`), por lo que no hay dependencias parciales. Ningún atributo no clave depende de otro no clave. |
| **`importadoras`** | ✔️ | ✔️ | ✔️ | Atributos atómicos. PK simple (`id_importadora`). La herencia (Minorista/Mayorista) se maneja sin redundancias estructurales. |
| **`productos`** | ✔️ | ✔️ | ✔️ | Se extrajeron los datos de importadoras y páginas web a sus propias tablas, vinculándolas mediante Claves Foráneas (FK). Esto elimina las dependencias transitivas. |
| **`clientes`** | ✔️ | ✔️ | ✔️ | No existen grupos repetitivos (un solo teléfono registrado por campo). Los atributos dependen funcionalmente de forma total y exclusiva del `ci`. |
| **`agentes`** | ✔️ | ✔️ | ✔️ | Datos de ubicación y contacto atómicos. Todas las columnas dependen únicamente de la clave primaria `ci`. |
| **`compras`** | ✔️ | ✔️ | ✔️ | Tabla asociativa. El atributo `cantidad` depende directamente de la transacción (la combinación de Cliente y Producto), cumpliendo la 2FN. |
| **`envios`** | ✔️ | ✔️ | ✔️ | Tabla asociativa. El `codigo_seguimiento` depende completamente de la generación del envío específico entre el Cliente y el Agente. |

### 2. Diccionario de Datos Técnico

| Tabla | Columna / Campo | Tipo de Dato Físico (PostgreSQL) | Restricción (Nulidad / Claves) | Descripción | 
| ----- | ----- | ----- | ----- | ----- | 
| **paginas_web** | `id_pagina` | SERIAL | PK, NOT NULL | Identificador único de la plataforma de origen. | 
|  | `marca` | VARCHAR(100) | NOT NULL | Marca comercial de la página web de compra. | 
|  | `modelo` | VARCHAR(100) | NOT NULL | Modelo o variante de gestión en la web. | 
|  | `rentabilidad_estimada` | NUMERIC(5,2) | NOT NULL | Porcentaje o valor de rentabilidad proyectada. | 
|  | `confiabilidad` | FLOAT | NOT NULL | Índice de confiabilidad de la fuente. | 
| **importadoras** | `id_importadora` | SERIAL | PK, NOT NULL | Identificador de la importadora proveedora. | 
|  | `nombre` | VARCHAR(100) | NOT NULL | Nombre comercial de la importadora. | 
|  | `peso` / `unidad` / `espacio` | VARCHAR(100) | NULLABLE | Atributos específicos según la modalidad (Minorista/Mayorista). | 
| **productos** | `id_producto` | VARCHAR(50) | PK, NOT NULL | Código o identificador único del artículo tecnológico. | 
|  | `nombre` | VARCHAR(150) | NOT NULL | Nombre o modelo comercial del producto. | 
|  | `precio` | NUMERIC(10,2) | NOT NULL | Precio unitario de venta. | 
|  | `caracteristicas` | TEXT | NULLABLE | Especificaciones técnicas del artículo. | 
|  | `stock` | INTEGER | NOT NULL | Cantidad disponible en inventario. | 
|  | `id_importadora` | INTEGER | FK, NOT NULL | Proveedor que suministra el producto. | 
|  | `id_pagina` | INTEGER | FK, NOT NULL | Página web donde se origina el producto. | 
| **clientes** | `ci` | VARCHAR(20) | PK, NOT NULL | Cédula de identidad o documento del cliente. | 
|  | `telefono` | VARCHAR(20) | NOT NULL | Número de contacto telefónico. | 
|  | `nombre_destinatario` | VARCHAR(150) | NOT NULL | Nombre de la persona que recibirá el pedido. | 
| **agentes** | `ci` | VARCHAR(20) | PK, NOT NULL | Cédula de identidad del agente de entrega. | 
|  | `numero` | INTEGER | NOT NULL | Número identificador interno del agente. | 
|  | `nombre` | VARCHAR(150) | NOT NULL | Nombre completo del agente. | 
|  | `ciudad` | VARCHAR(100) | NOT NULL | Ciudad donde opera el agente. | 
|  | `calle_barrio` | VARCHAR(150) | NOT NULL | Dirección física o zona de entrega. | 
| **compras** | `id_compra` | SERIAL | PK, NOT NULL | Identificador de la transacción de compra. | 
|  | `id_producto` | VARCHAR(50) | FK, NOT NULL | Producto adquirido. | 
|  | `ci_cliente` | VARCHAR(20) | FK, NOT NULL | Cliente que efectúa la compra. | 
|  | `cantidad` | INTEGER | NOT NULL | Cantidad de unidades compradas. | 
| **envios** | `id_envio` | SERIAL | PK, NOT NULL | Identificador del registro de envío. | 
|  | `ci_cliente` | VARCHAR(20) | FK, NOT NULL | Cliente destinatario del envío. | 
|  | `ci_agente` | VARCHAR(20) | FK, NOT NULL | Agente asignado para la entrega. | 
|  | `codigo_seguimiento` | VARCHAR(100) | NOT NULL, UNIQUE | Código de rastreo del paquete. | 

#### Criterios para la selección de tipos de datos

1. **`NUMERIC(p,s)` para valores monetarios y porcentajes.** Los tipos de coma flotante (`FLOAT`) representan valores de forma aproximada y pueden introducir pequeñas diferencias de redondeo. Por ello, el precio se define como `NUMERIC(10,2)` y la rentabilidad estimada como `NUMERIC(5,2)`: ambos almacenan decimales exactos con dos posiciones decimales. Las operaciones que excedan esa escala todavía pueden requerir redondeo.
2. **`SERIAL` para claves primarias numéricas autogeneradas.** En PostgreSQL, `SERIAL` configura una secuencia que genera automáticamente un valor al insertar una fila, evitando que la aplicación tenga que calcular el siguiente identificador. La generación es segura ante inserciones concurrentes; las secuencias pueden dejar saltos y no garantizan identificadores consecutivos.
3. **`INTEGER` para números enteros.** Se utiliza para cantidades de inventario, unidades compradas y claves foráneas numéricas. `INT` es un alias de `INTEGER` en PostgreSQL; `INTEGER` es también el nombre definido por el estándar SQL para este tipo entero.
4. **`VARCHAR(n)` para texto con límite conocido y `TEXT` para texto sin límite fijo.** Por ejemplo, se limita la cédula a 20 caracteres y el nombre a 150. En PostgreSQL, `VARCHAR(n)` hace cumplir el máximo indicado, mientras que `TEXT` permite almacenar descripciones de longitud variable sin un máximo declarado. `VARCHAR` y `TEXT` tienen un rendimiento y almacenamiento comparables; la elección responde al límite requerido, no a una optimización de espacio.

## 🏗️ FASE 3: Implementación DDL (Creación del Esquema Físico)
En esta fase, el diseño lógico se tradujo a scripts SQL ejecutables en PostgreSQL. Se aplicaron reglas estrictas de integridad y optimización para asegurar la robustez de la base de datos:
- **Tipos de Datos Físicos:** Se optimizó el almacenamiento utilizando tipos específicos como `SERIAL` (para identificadores autoincrementales), `VARCHAR` (textos cortos), `TEXT` (textos largos), `NUMERIC` (valores monetarios) e `INTEGER` (cantidades numéricas).
- **Restricciones de Integridad:** Se implementaron `PRIMARY KEY` para identificar registros, `NOT NULL` para evitar datos vacíos, `DEFAULT` para asignar valores iniciales automáticos y `CHECK` para aplicar lógicas de negocio (ej. evitar precios negativos o nulos).
- **Integridad Referencial (Foreign Keys):** Se conectaron las tablas dependientes usando `FOREIGN KEY` con cláusulas de reacción como `ON UPDATE CASCADE` (para propagar cambios de ID) y `ON DELETE RESTRICT` (para proteger el historial de compras y envíos).
- **Optimización con Índices:** Se aplicaron comandos `CREATE INDEX` en columnas clave para acelerar búsquedas frecuentes en el catálogo sin requerir lecturas completas de las tablas.

## 📈 FASE 4: Poblamiento (DML), Consultas y Transacciones

### 1. Poblamiento Sintético y Consultas Multitabla
Se generó un dataset de 50 registros por tabla (utilizando generadores de datos) para someter el sistema a pruebas de estrés. Las consultas se diseñaron ocultando los identificadores técnicos para el cliente final mediante composiciones:

- **`INNER JOIN`**: Para mostrar un catálogo limpio cruzando productos con sus respectivas importadoras y páginas de origen.
- **`LEFT JOIN` / `RIGHT JOIN`**: Para auditar la actividad cruzada, como listar a todos los clientes (hayan comprado o no) o verificar agentes libres sin envíos asignados.
- **`FULL OUTER JOIN`**: Para obtener el panorama absoluto del inventario contrastando los productos en stock frente a las compras realizadas.

### 2. Consultas de Agregación y Agrupación
Se diseñaron reportes estadísticos para el negocio:

- Conteo (`COUNT`) y sumatorias (`SUM`) para totales de stock y clientes.
- Uso de `GROUP BY` combinado con `AVG` para promedios (ej. precio por página web) o `SUM` para el volumen de ventas por categoría.
- Filtros post-agrupación mediante `HAVING` para identificar "productos estrella" basándose en el volumen total vendido.

### 3. Operaciones Transaccionales (ACID)
Se implementaron bloques de seguridad usando `BEGIN TRANSACTION`, `COMMIT` y `ROLLBACK`. Esto permite ejecutar operaciones compuestas de forma segura.**Ejemplo de negocio:** Al registrar una nueva venta en la tabla `compras`, la transacción descuenta automáticamente la misma cantidad del inventario en la tabla `productos`. Si el motor detecta una inconsistencia (como intentar reducir el stock por debajo de cero), toda la operación se aborta mediante un *Rollback*, protegiendo la integridad de los datos.
