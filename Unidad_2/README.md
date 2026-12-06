# 📐 FASE 2: Diseño Lógico y Normalización

## 🛒 Proyecto de curso

**Sistema de gestión de un negocio de comercio electrónico**

Proyecto realizado para la materia **Base de Datos 1** de la carrera de Ingeniería Informática de la Universidad Autónoma Gabriel René Moreno (UAGRM).

* **Materia:** Base de Datos 1
* **Registro:** `220000417`
* **Autor:** Gabriel Romulo Arnez Joven
* **Docente:** Ing. Juan Carlos Peinado Pereira

---

## 1. 🔄 Transformación del Modelo Conceptual al Esquema Relacional

A partir del Diagrama Entidad-Relación y el Diagrama de Clases UML, el modelo relacional se estructura en las siguientes tablas con sus respectivas Claves Primarias (**PK**) y Claves Foráneas (**FK**):

1. **`paginas_web`**
   * `id_pagina` (**PK**)
   * `marca` (VARCHAR)
   * `modelo` (VARCHAR)
   * `rentabilidad_estimada` (FLOAT)
   * `confiabilidad` (FLOAT)

2. **`importadoras`** *(Tabla base para la jerarquía de herencia)*
   * `id_importadora` (**PK**)
   * `nombre` (VARCHAR)
   * `tipo` (VARCHAR — Discriminante: *Minorista* o *Mayorista*)
   * `peso` (VARCHAR, NULLABLE — Aplicable en modalidad minorista por peso)
   * `unidad` (VARCHAR, NULLABLE — Aplicable en modalidad minorista por unidad)
   * `espacio` (VARCHAR, NULLABLE — Aplicable en modalidad mayorista por espacio)

3. **`productos`**
   * `id_producto` (**PK**)
   * `nombre` (VARCHAR)
   * `precio` (FLOAT)
   * `caracteristicas` (TEXT)
   * `stock` (INT)
   * `id_importadora` (**FK** hacia `importadoras`)
   * `id_pagina` (**FK** hacia `paginas_web` — Relación *"Origen web"*)

4. **`clientes`**
   * `ci` (**PK**)
   * `telefono` (VARCHAR)
   * `nombre_destinatario` (VARCHAR)

5. **`agentes`**
   * `ci` (**PK**)
   * `numero` (INT)
   * `nombre` (VARCHAR)
   * `ciudad` (VARCHAR)
   * `calle_barrio` (VARCHAR)

6. **`compras`** *(Tabla asociativa por relación N:M entre Productos y Clientes)*
   * `id_compra` (**PK** autoincremental)
   * `id_producto` (**FK** hacia `productos`)
   * `ci_cliente` (**FK** hacia `clientes`)
   * `cantidad` (INT — Atributo propio de la relación)

7. **`envios`** *(Tabla asociativa por relación N:M entre Clientes y Agentes)*
   * `id_envio` (**PK** autoincremental)
   * `ci_cliente` (**FK** hacia `clientes`)
   * `ci_agente` (**FK** hacia `agentes`)
   * `codigo_seguimiento` (VARCHAR)

---

## 2. 🧹 Demostración de Normalización (1FN, 2FN, 3FN)

| Tabla | Primera Forma Normal (1FN) | Segunda Forma Normal (2FN) | Tercera Forma Normal (3FN) | 
| ----- | ----- | ----- | ----- | 
| **`paginas_web`** | Todos sus atributos (`marca`, `modelo`, `rentabilidad_estimada`, `confiabilidad`) contienen valores atómicos sin grupos repetitivos. | Depende íntegramente de su clave primaria simple `id_pagina`. | No existen dependencias transitivas entre los atributos de marca, modelo y métricas de rentabilidad. | 
| **`importadoras`** | Cada campo almacena un único valor atómico correspondiente a la importadora y su modalidad. | Todos los atributos dependen completamente de `id_importadora`. | Los datos de la importadora están aislados de los productos, evitando redundancia en cada artículo. | 
| **`productos`** | El identificador, nombre, precio, características y stock representan valores únicos por fila. | Cada atributo describe directamente al producto identificado por `id_producto`. | Los datos del proveedor y de la web se referencian mediante `id_importadora` e `id_pagina` (FK), eliminando dependencias transitivas. | 
| **`clientes`** | El documento (`ci`), teléfono y nombre del destinatario son atómicos. | Todos los campos dependen por completo de la clave primaria `ci`. | No hay atributos no clave que dependan entre sí dentro de la tabla. | 
| **`agentes`** | Cada campo de identificación y ubicación (`ciudad`, `calle_barrio`) contiene un valor indivisible. | Todos los atributos dependen únicamente de la clave primaria `ci` del agente. | La ubicación operativa del agente depende directamente de su identidad, sin dependencias externas. | 
| **`compras`** | Registra una única transacción atómica por fila entre producto y cliente. | El atributo `cantidad` depende funcionalmente de la combinación completa de la compra (`id_compra` / producto-cliente), sin dependencias parciales. | Los detalles del producto y del cliente no se duplican; se vinculan mediante `id_producto` y `ci_cliente`. | 
| **`envios`** | Contiene un único código de seguimiento atómico por registro de entrega. | El `codigo_seguimiento` depende íntegramente de la clave del envío y los participantes asociados. | La información del cliente y del agente se mantiene normalizada en sus propias tablas mediante `ci_cliente` y `ci_agente`. | 

---

## 3. 📖 Diccionario de Datos Técnico

| Tabla | Columna / Campo | Tipo de Dato Lógico | Restricción (Nulidad / Claves) | Descripción | 
| ----- | ----- | ----- | ----- | ----- | 
| **`paginas_web`** | `id_pagina` | INT / SERIAL | PK, NOT NULL | Identificador único de la plataforma de origen. | 
|  | `marca` | VARCHAR(100) | NOT NULL | Marca comercial de la página web de compra. | 
|  | `modelo` | VARCHAR(100) | NOT NULL | Modelo o variante de gestión en la web. | 
|  | `rentabilidad_estimada` | FLOAT | NOT NULL | Porcentaje o valor de rentabilidad proyectada. | 
|  | `confiabilidad` | FLOAT | NOT NULL | Índice de confiabilidad de la fuente. | 
| **`importadoras`** | `id_importadora` | INT / SERIAL | PK, NOT NULL | Identificador de la importadora proveedora. | 
|  | `nombre` | VARCHAR(100) | NOT NULL | Nombre comercial de la importadora. | 
|  | `tipo` | VARCHAR(50) | NOT NULL | Discriminante de modalidad (*Minorista* / *Mayorista*). | 
|  | `peso` | VARCHAR(100) | NULLABLE | Detalle de peso (modalidad minorista por peso). | 
|  | `unidad` | VARCHAR(100) | NULLABLE | Detalle por unidad (modalidad minorista por unidad). | 
|  | `espacio` | VARCHAR(100) | NULLABLE | Detalle de espacio en contenedor (modalidad mayorista). | 
| **`productos`** | `id_producto` | VARCHAR(50) | PK, NOT NULL | Código o identificador único del artículo tecnológico. | 
|  | `nombre` | VARCHAR(150) | NOT NULL | Nombre o modelo comercial del producto. | 
|  | `precio` | FLOAT | NOT NULL | Precio unitario de venta. | 
|  | `caracteristicas` | TEXT | NULLABLE | Especificaciones técnicas del artículo. | 
|  | `stock` | INT | NOT NULL | Cantidad disponible en inventario. | 
|  | `id_importadora` | INT | FK, NOT NULL | Proveedor que suministra el producto. | 
|  | `id_pagina` | INT | FK, NOT NULL | Página web donde se origina el producto. | 
| **`clientes`** | `ci` | VARCHAR(20) | PK, NOT NULL | Cédula de identidad o documento del cliente. | 
|  | `telefono` | VARCHAR(20) | NOT NULL | Número de contacto telefónico. | 
|  | `nombre_destinatario` | VARCHAR(150) | NOT NULL | Nombre de la persona que recibirá el pedido. | 
| **`agentes`** | `ci` | VARCHAR(20) | PK, NOT NULL | Cédula de identidad del agente de entrega. | 
|  | `numero` | INT | NOT NULL | Número identificador interno del agente. | 
|  | `nombre` | VARCHAR(150) | NOT NULL | Nombre completo del agente. | 
|  | `ciudad` | VARCHAR(100) | NOT NULL | Ciudad donde opera el agente. | 
|  | `calle_barrio` | VARCHAR(150) | NOT NULL | Dirección física o zona de entrega. | 
| **`compras`** | `id_compra` | INT / SERIAL | PK, NOT NULL | Identificador de la transacción de compra. | 
|  | `id_producto` | VARCHAR(50) | FK, NOT NULL | Producto adquirido. | 
|  | `ci_cliente` | VARCHAR(20) | FK, NOT NULL | Cliente que efectúa la compra. | 
|  | `cantidad` | INT | NOT NULL | Cantidad de unidades compradas. | 
| **`envios`** | `id_envio` | INT / SERIAL | PK, NOT NULL | Identificador del registro de envío. | 
|  | `ci_cliente` | VARCHAR(20) | FK, NOT NULL | Cliente destinatario del envío. | 
|  | `ci_agente` | VARCHAR(20) | FK, NOT NULL | Agente asignado para la entrega. | 
|  | `codigo_seguimiento` | VARCHAR(100) | NOT NULL, UNIQUE | Código de rastreo del paquete. | 

**1. De FLOAT a NUMERIC(p,s) para Precios y Porcentajes:

- El problema de FLOAT: El tipo FLOAT almacena los números de forma "aproximada" (coma flotante). Esto significa que al hacer cálculos matemáticos o sumar muchos precios, pueden ocurrir errores de redondeo (por ejemplo, que un valor de 10.00 se guarde internamente como 9.9999999).

- La solución NUMERIC: En el comercio electrónico y sistemas financieros, la precisión exacta es obligatoria. Por eso elegimos NUMERIC(10,2) para el precio y NUMERIC(5,2) para la rentabilidad. Esto garantiza que los cálculos de dinero sean 100% exactos, reservando 2 espacios estrictos para los centavos o decimales.

2. Uso de SERIAL para Claves Primarias (PK):

- En el diseño lógico solo decíamos que era un INT. Sin embargo, en la vida real, no es eficiente que el usuario o el sistema tenga que buscar cuál fue el último ID insertado para sumarle 1 manualmente.

- Al asignar el tipo físico SERIAL a identificadores como id_compra o id_envio, le indicamos a PostgreSQL que cree una secuencia automática subyacente. Así, la base de datos se encarga de autoincrementar el número de forma segura cada vez que se registra una nueva transacción.

3. Uso de INTEGER en lugar del genérico INT:

- Aunque en PostgreSQL INT funciona como un alias, INTEGER es el estándar oficial de SQL (ANSI SQL) para números enteros de 4 bytes. Utilizar la nomenclatura oficial demuestra un modelado más riguroso y formal para el control de inventario (stock) y volúmenes (cantidad).

4. Diferenciación entre VARCHAR(n) y TEXT:

- VARCHAR(n): Se aplicó a campos que tienen un límite de longitud predecible (como el ci de 20 caracteres o un nombre de 150). Esto optimiza el espacio en disco y actúa como una primera capa de validación (evitando que alguien ingrese un texto infinito por error).

- TEXT: Se reservó exclusivamente para las caracteristicas del producto, ya que es el tipo físico más eficiente en PostgreSQL para almacenar descripciones de longitud impredecible o muy largas, sin penalizar el rendimiento.
**

