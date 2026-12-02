# Unidad 1: Introducción a los Sistemas de Base de Datos

## 1. Introducción y conceptos generales

### ¿Qué es un dato?

Un dato es una representación simbólica de hechos, objetos o conceptos sobre los que puede realizarse un procesamiento. Por sí solo puede no tener mucho significado; al organizarse dentro de un contexto adquiere valor como información.

Ejemplo: `GABRIEL ARNEZ `, `123456789`, `CARRERA DE INFORMATICA` son datos relacionados con un estudiante.

### ¿Qué es una base de datos?

Una **base de datos (BD)** es una colección organizada de datos relacionados y estructurados para representar hechos de un determinado dominio del mundo real. El objetivo es almacenar, consultar, actualizar y eliminar información de manera eficiente y con control.

Una base de datos tiene las siguientes características:

- Contenido persistente y compartido.
- Organización mediante tablas, documentos, grafos u otros modelos.
- Integridad y consistencia de los datos.
- Separación de la estructura con respecto a las aplicaciones que la utilizan.

### ¿Qué es un Sistema de Gestión de Base de Datos?

Un **Sistema de Gestión de Base de Datos (SGBD)** es el conjunto de software que permite crear, administrar y utilizar una base de datos. Entre sus funciones se encuentran el acceso a los datos, la aplicación de restricciones, el control de usuarios y permisos, la recuperación ante fallos y el procesamiento de transacciones.

Una base de datos no debe confundirse con el SGBD:

- **Base de datos:** los datos almacenados y su estructura.
- **SGBD:** el software que administra la base de datos.
- **Sistema de base de datos:** el conjunto formado por la base de datos, el SGBD, los usuarios y las aplicaciones.

```mermaid
flowchart LR
    U[Usuarios y aplicaciones] --> I[Interfaz del SGBD]
    I --> S[Sistema de gestión de base de datos]
    S --> D[(Base de datos)]
    S --> M[Metadatos del catálogo]
```

### Metadatos

Los **metadatos** describen la estructura de la base de datos: nombres de tablas, nombres y tipos de columnas, claves, restricciones, relaciones e índices. Se almacenan en el catálogo o diccionario del sistema.

Por ejemplo, en una tabla `clientes`, el metadato puede indicar que `ci` es una clave primaria de tipo `VARCHAR(20)` y que no admite valores nulos.

### Archivos tradicionales frente a bases de datos

| Aspecto | Sistema basado en archivos | Base de datos |
|---|---|---|
| Organización | Archivos independientes administrados por cada aplicación | Datos integrados y administrados por un SGBD |
| Redundancia | Puede existir la misma información en varios archivos | Se reduce mediante diseño y reglas |
| Consistencia | Cada programa puede actualizar datos de forma distinta | Se aplican restricciones e integridad centralizada |
| Acceso concurrente | Control limitado | Control de usuarios y transacciones |
| Recuperación | Dependiente de copias o programas específicos | Registro de cambios, respaldo y recuperación |
| Vistas | Una estructura principal por programa | Diferentes vistas para distintos usuarios |

## 2. Características del enfoque de bases de datos

### Naturaleza autodescriptiva

El sistema contiene metadatos que describen la estructura y las relaciones de los datos almacenados. De esta manera, el SGBD puede interpretar la base de datos sin depender de una representación definida dentro de cada programa.

```mermaid
flowchart LR
    AP[Aplicación] --> CAT[Catálogo y metadatos]
    CAT --> EST[Estructura: tablas, columnas y restricciones]
    EST --> DAT[(Datos)]
```

### Aislamiento entre programas y datos

El **aislamiento programa-dato** o independencia de datos permite que la estructura física o lógica cambie sin obligar a modificar todos los programas. Esta independencia puede ser:

- **Física:** el almacenamiento cambia, pero las vistas externas no se afectan.
- **Lógica:** cambia la estructura conceptual sin modificar necesariamente todas las aplicaciones.

### Soporte para múltiples vistas

Una vista es una representación de los datos adaptada a las necesidades de un usuario o aplicación. Puede ocultar columnas, combinar tablas y aplicar restricciones de acceso.

Ejemplos:

- Un cliente puede consultar nombre, precio y stock de los productos.
- Un vendedor puede registrar compras y consultar datos del cliente.
- Un administrador puede ver costos, reportes e información completa.
- Un agente solo necesita visualizar dirección y datos necesarios para entregar pedidos.

### Compartición de datos y transacciones multiusuario

El SGBD permite que varios usuarios accedan simultáneamente a la información. Para evitar que operaciones concurrentes produzcan errores, utiliza transacciones y mecanismos de control de concurrencia.

Una transacción posee las propiedades **ACID**:

- **Atomicidad:** todas las operaciones se realizan o ninguna se realiza.
- **Consistencia:** la transacción lleva la base de datos de un estado válido a otro.
- **Aislamiento:** una transacción no debe interferir indebidamente con otra.
- **Durabilidad:** los cambios confirmados permanecen después de una falla.

Ejemplo: al confirmar una compra, se registra la compra y se reduce el stock. Si el stock es insuficiente, se ejecuta un `ROLLBACK` y ambas operaciones se revierten.

## 3. Actores de los sistemas de base de datos

| Actor | Función |
|---|---|
| Administrador de base de datos (DBA) | Instala y configura el SGBD, crea usuarios, controla permisos, realiza respaldos y controla el rendimiento |
| Diseñador de la base de datos | Analiza el negocio y define entidades, relaciones, restricciones y normalización |
| Analista de sistemas | Levanta requisitos y comunica las necesidades entre usuarios y desarrolladores |
| Desarrollador de aplicaciones | Construye aplicaciones que acceden a la base de datos mediante consultas o interfaces |
| Usuarios finales | Consultan, registran o modifican datos según sus permisos |
| Usuarios ocasionales | Ejecutan consultas especiales o reportes sin utilizar regularmente una aplicación |

## 4. Implicaciones del enfoque de bases de datos

Las principales implicaciones son:

- Centralización de datos y control de redundancia.
- Uso de un modelo y reglas comunes para toda la organización.
- Administración de permisos y seguridad.
- Protección mediante restricciones, respaldos y recuperación.
- Mayor facilidad para compartir datos y generar reportes.
- Necesidad de hardware, licencias, administración y capacitación.
- Riesgo concentrado: una falla grave puede afectar a muchos usuarios y aplicaciones.

### Ventajas sobre los sistemas tradicionales de archivos

1. Menor redundancia e inconsistencia.
2. Independencia entre datos y aplicaciones.
3. Acceso flexible mediante consultas.
4. Mayor integridad y consistencia.
5. Soporte para múltiples usuarios.
6. Seguridad centralizada.
7. Recuperación ante fallos.
8. Uso compartido de datos.
9. Mejor escalabilidad y mantenimiento.

## 5. Arquitectura del SGBD: modelo ANSI/SPARC

La arquitectura de tres niveles separa cómo se almacenan los datos de cómo los perciben los usuarios.

```mermaid
flowchart TD
    N1[Nivel externo o de vistas]
    N2[Nivel conceptual]
    N3[Nivel interno o físico]

    U1[Administrador] --> N1
    U2[Vendedor] --> N1
    U3[Cliente] --> N1
    N1 -->|Mapeo externo-conceptual| N2
    N2 -->|Mapeo conceptual-interno| N3
    N3 --> A[(Archivos y estructuras físicas)]
```

### Nivel interno

Describe cómo se almacenan realmente los datos: archivos, bloques, índices, páginas y técnicas de organización. Corresponde a la implementación física.

### Nivel conceptual

Describe la estructura completa de la base de datos y las relaciones entre datos, sin considerar detalles físicos. Se representa mediante el modelo lógico, por ejemplo con tablas y claves.

### Nivel externo

Contiene las vistas necesarias para cada usuario o grupo de usuarios. Permite presentar solamente la información autorizada y mantener independencia respecto de los niveles inferiores.

Ejemplo en el sistema e-commerce:

| Vista | Datos visibles |
|---|---|
| Catálogo público | Producto, nombre, precio y stock disponible |
| Cliente | Datos personales, compras realizadas y estado del envío |
| Agente | Nombre del destinatario, dirección y código de seguimiento |
| Administración | Clientes, importadoras, compras, stock y reportes |

## 6. Lenguajes e interfaces de un SGBD

### Lenguajes

- **DDL (Data Definition Language):** define o modifica estructuras. Ejemplos: `CREATE TABLE`, `ALTER TABLE` y `DROP TABLE`.
- **DML (Data Manipulation Language):** manipula datos. Ejemplos: `INSERT`, `UPDATE` y `DELETE`.
- **DQL (Data Query Language):** consulta datos, especialmente mediante `SELECT`.
- **DCL (Data Control Language):** controla permisos. Ejemplos: `GRANT` y `REVOKE`.
- **TCL (Transaction Control Language):** administra transacciones mediante `BEGIN`, `COMMIT` y `ROLLBACK`.

### Interfaces de usuario

- Interfaz gráfica o formulario.
- Interfaz web.
- Consola o línea de comandos SQL.
- Lenguajes de programación conectados mediante API o controlador.
- Herramientas administrativas y generadores de reportes.
- Consultas por lenguaje natural, aunque pueden requerir límites y validaciones adicionales.

## 7. Clasificación de los SGBD

### Por modelo de datos

- **Relacional:** organiza datos en tablas relacionadas mediante claves. Ejemplo: PostgreSQL.
- **Jerárquico:** utiliza una estructura de árbol.
- **De red:** permite relaciones más complejas que el modelo jerárquico.
- **Orientado a objetos:** combina conceptos de base de datos y programación orientada a objetos.
- **Documental:** almacena documentos, normalmente en formato JSON o similar.
- **Clave-valor:** almacena pares de clave y valor.
- **Columnares:** optimizados para análisis sobre grandes volúmenes de datos.
- **Grafos:** representan entidades y relaciones mediante nodos y aristas.

### Por número de usuarios

- **Monousuario:** solo admite un usuario a la vez.
- **Multiusuario:** permite varios usuarios y aplicaciones simultáneas.
- **Monositio:** operaciones realizadas en una sola ubicación.
- **Centralizado o distribuido:** según se encuentre la información y el procesamiento en un servidor o en varios.

### Por distribución

- **Centralizado:** base de datos administrada desde un único sistema.
- **Distribuido:** datos repartidos en varios nodos conectados.
- **Homogéneo:** todos los sitios utilizan el mismo SGBD.
- **Heterogéneo:** los sitios pueden utilizar SGBD o modelos diferentes.
- **Replicado:** copia de datos en varios sitios para disponibilidad o rendimiento.

## 8. Ventajas de utilizar un SGBD

- Control centralizado y seguridad.
- Integridad de datos mediante claves y restricciones.
- Menor redundancia.
- Acceso concurrente controlado.
- Mecanismos de respaldo y recuperación.
- Independencia de datos.
- Soporte de transacciones.
- Consulta flexible mediante SQL.
- Administración de permisos y auditoría.
- Facilita el crecimiento y el mantenimiento del sistema.

## 9. Cuándo no utilizar un SGBD

El uso de un SGBD no siempre es la mejor solución. Puede omitirse o utilizarse una solución más simple cuando:

- El volumen de datos es muy pequeño y tiene un uso local.
- No existen necesidades de compartir datos ni concurrencia.
- Las operaciones son simples y no requieren consultas complejas.
- Se busca minimizar recursos de infraestructura y administración.
- El sistema necesita leer archivos temporales o procesar datos externos sin persistencia de negocio.
- Existe un formato especializado o una biblioteca adecuada para el problema.

Los sistemas basados en archivos pueden ser suficientes para configuraciones locales, pequeños programas o archivos temporales. Sin embargo, si el proyecto crece, comparte información o necesita integridad y recuperación, puede ser necesario migrar a un SGBD.

## Scripts de ejemplo

El archivo [ejemplos.sql](ejemplos.sql) contiene ejemplos de:

- DDL para crear tablas, claves y restricciones.
- DML para insertar, actualizar y eliminar datos.
- Consultas con filtros, ordenamiento y combinaciones.
- Consultas de agregación y agrupamiento.
- Una transacción ACID para registrar ventas y actualizar el inventario.
- Una vista y ejemplos básicos de permisos.

## Resumen

Los sistemas de bases de datos permiten representar información real, compartirla entre usuarios y controlar su integridad. Un SGBD funciona como intermediario entre las aplicaciones y los datos, proporciona seguridad y concurrencia, e implementa la arquitectura de niveles que separa la forma lógica de la forma física de almacenamiento.

## 👨‍🏫 Datos académicos

- **Autor:** Gabriel Romulo Arnez Joven
- **Registro:** `220000417`
- **Materia:** Bases de Datos
- **Docente:** Ing. Juan Carlos Peinado Pereira