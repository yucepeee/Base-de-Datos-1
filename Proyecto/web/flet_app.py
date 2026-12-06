"""Tienda web sencilla construida con Flet y conectada a PostgreSQL."""

import sys
from pathlib import Path

import flet as ft
import psycopg2
from dotenv import load_dotenv

# Agrega la carpeta principal para que los imports funcionen al ejecutar desde web.
RUTA_PROYECTO = Path(__file__).resolve().parents[1]
if str(RUTA_PROYECTO) not in sys.path:
    sys.path.insert(0, str(RUTA_PROYECTO))

from models.db_connector import PROJECT_ROOT
from models.web_model import WebModel

# Lee la configuracion local para que Flet pueda acceder a PostgreSQL.
load_dotenv(PROJECT_ROOT / ".env", override=False)
COLOR_PRINCIPAL = "#174ea6"
COLOR_FONDO = "#f5f7fb"


def main(page: ft.Page):
    """Dibuja las pantallas del catalogo, cuenta, carrito y confirmacion."""
    page.title = "TecnoTienda Bolivia"
    page.theme = ft.Theme(color_scheme_seed=COLOR_PRINCIPAL)
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = COLOR_FONDO
    page.padding = 0
    page.scroll = ft.ScrollMode.AUTO

    # Los mensajes se guardan mientras se redibuja la pantalla actual.
    estado = {"mensaje": "", "tipo": "info"}

    def mensaje(texto: str, tipo: str = "info"):
        """Guarda y presenta un mensaje en la pantalla actual."""
        estado["mensaje"] = texto
        estado["tipo"] = tipo
        dibujar()

    def usuario_id():
        """Devuelve el identificador de la cuenta guardado en esta sesion."""
        return page.session.store.get("usuario_id")

    def carrito_actual():
        """Recupera el carrito de la sesion; solo guarda IDs y cantidades."""
        return page.session.store.get("carrito") or {}

    def guardar_carrito(carrito: dict):
        """Actualiza la colección de productos y cantidades guardada en la sesión."""
        page.session.store.set("carrito", carrito)

    def abrir(pantalla: str):
        """Cambia de pantalla y protege el acceso al formulario de pedidos."""
        # El formulario del pedido solo se abre para clientes con cuenta activa.
        if pantalla == "pedido" and not usuario_id():
            page.session.store.set("pantalla", "ingreso")
            estado["mensaje"] = "Inicia sesión o crea una cuenta para realizar tu pedido."
            estado["tipo"] = "info"
            dibujar()
            return
        page.session.store.set("pantalla", pantalla)
        estado["mensaje"] = ""
        dibujar()

    def boton(texto: str, accion, icono=None, estilo=None):
        """Construye un botón Flet con texto, acción e icono opcionales."""
        return ft.Button(
            content=texto,
            icon=icono,
            on_click=accion,
            style=estilo,
        )

    def campo(etiqueta: str, password: bool = False, multilinea: bool = False):
        """Crea campos consistentes para los formularios de la tienda."""
        return ft.TextField(
            label=etiqueta,
            password=password,
            can_reveal_password=password,
            multiline=multilinea,
            min_lines=3 if multilinea else 1,
            border=ft.OutlineInputBorder(border_radius=10),
        )

    def contenedor_formulario(titulo: str, controles: list):
        """Centra los formularios y evita que se estiren demasiado."""
        return ft.Container(
            width=520,
            padding=24,
            border_radius=16,
            bgcolor=ft.Colors.WHITE,
            content=ft.Column(
                controls=[ft.Text(titulo, size=24, weight=ft.FontWeight.BOLD), *controles],
                spacing=14,
            ),
        )

    def agregar_producto(producto_id: str, disponible: int):
        """Añade una unidad al carrito y verifica el stock disponible."""
        carrito = dict(carrito_actual())
        cantidad = int(carrito.get(producto_id, 0)) + 1
        if cantidad > disponible:
            mensaje("No hay suficiente stock disponible para esa cantidad.", "error")
            return
        carrito[producto_id] = cantidad
        guardar_carrito(carrito)
        mensaje("Producto agregado al carrito.", "success")

    def contenido_catalogo():
        """Construye la pantalla pública con búsqueda y tarjetas de productos."""
        busqueda = campo("Buscar por nombre o código")
        busqueda.value = page.session.store.get("busqueda") or ""

        def buscar(_):
            """Guarda el término ingresado y vuelve a consultar el catálogo."""
            page.session.store.set("busqueda", busqueda.value.strip())
            dibujar()

        productos = WebModel.list_catalog(busqueda.value or "")
        tarjetas = []
        for producto in productos:
            producto_id, nombre, detalle, precio, stock = producto[:5]
            disponible = int(stock or 0)
            tarjetas.append(
                ft.Container(
                    width=300,
                    padding=18,
                    margin=8,
                    border_radius=14,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.Border.all(1, "#e1e7f0"),
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.Icons.DEVICES, size=32, color=COLOR_PRINCIPAL),
                            ft.Text(nombre, size=18, weight=ft.FontWeight.BOLD),
                            ft.Text(detalle or "Producto tecnológico", color="#526174"),
                            ft.Text(f"Bs {float(precio):,.2f}", size=18, color=COLOR_PRINCIPAL,
                                    weight=ft.FontWeight.BOLD),
                            ft.Text(f"Disponible: {disponible}"),
                            boton(
                                "Agregar al carrito",
                                lambda _, pid=str(producto_id), stock_actual=disponible:
                                    agregar_producto(pid, stock_actual),
                                icono=ft.Icons.ADD_SHOPPING_CART,
                            ),
                        ],
                        spacing=10,
                    ),
                )
            )

        if not tarjetas:
            tarjetas = [ft.Text("No se encontraron productos.", size=16)]

        return ft.Column(
            controls=[
                ft.Text("Catálogo de tecnología", size=28, weight=ft.FontWeight.BOLD),
                ft.Text("Productos disponibles en Bolivia, con precios en bolivianos."),
                ft.Row(
                    controls=[
                        ft.Container(content=busqueda, expand=True),
                        boton("Buscar", buscar, icono=ft.Icons.SEARCH),
                    ],
                ),
                ft.Row(controls=tarjetas, wrap=True, spacing=8, run_spacing=8),
            ],
            spacing=18,
        )

    def contenido_ingreso():
        """Construye el formulario de inicio de sesión."""
        ci = campo("Carnet de identidad (CI)")
        clave = campo("Contraseña", password=True)

        def ingresar(_):
            """Autentica al usuario y abre la sesión web."""
            try:
                cuenta = WebModel.authenticate(ci.value.strip(), clave.value)
            except Exception:
                mensaje("No se pudo conectar con la tienda. Intenta nuevamente.", "error")
                return
            if not cuenta:
                mensaje("CI o contraseña incorrectos.", "error")
                return
            page.session.store.set("usuario_id", cuenta[0])
            page.session.store.set("nombre_usuario", cuenta[1])
            mensaje(f"Bienvenido/a, {cuenta[1]}.", "success")
            abrir("catalogo")

        return contenedor_formulario(
            "Iniciar sesión",
            [ci, clave, boton("Ingresar", ingresar),
             ft.TextButton("Crear una cuenta", on_click=lambda _: abrir("registro"))],
        )

    def contenido_registro():
        """Construye el formulario de creación de una cuenta nueva."""
        ci = campo("Carnet de identidad (CI)")
        nombre = campo("Nombre completo")
        telefono = campo("Teléfono")
        clave = campo("Contraseña (mínimo 8 caracteres)", password=True)
        confirmar = campo("Repetir contraseña", password=True)

        def registrar(_):
            """Valida el registro, crea la cuenta y inicia la sesión."""
            if not all((ci.value.strip(), nombre.value.strip(), telefono.value.strip())):
                mensaje("Completa todos los datos.", "error")
                return
            if len(clave.value) < 8:
                mensaje("La contraseña debe tener al menos 8 caracteres.", "error")
                return
            if clave.value != confirmar.value:
                mensaje("Las contraseñas no coinciden.", "error")
                return
            try:
                nuevo_id = WebModel.register_user(
                    ci.value.strip(), nombre.value.strip(), telefono.value.strip(), clave.value
                )
            except psycopg2.IntegrityError:
                mensaje("Ese CI ya está registrado. Prueba iniciar sesión.", "error")
                return
            except Exception:
                mensaje("No se pudo crear la cuenta. Revisa los datos e inténtalo de nuevo.", "error")
                return
            page.session.store.set("usuario_id", nuevo_id)
            page.session.store.set("nombre_usuario", nombre.value.strip())
            mensaje("Cuenta creada. Ya puedes confirmar tu pedido.", "success")
            abrir("catalogo")

        return contenedor_formulario(
            "Crear cuenta",
            [ci, nombre, telefono, clave, confirmar, boton("Registrarme", registrar),
             ft.TextButton("Ya tengo una cuenta", on_click=lambda _: abrir("ingreso"))],
        )

    def contenido_carrito():
        """Construye la vista editable del carrito y su total estimado."""
        carrito = dict(carrito_actual())
        productos = WebModel.products_for_cart(list(carrito.keys()))
        filas = []
        total = 0
        for producto in productos:
            producto_id, nombre, detalle, precio, stock = producto[:5]
            cantidad = int(carrito.get(producto_id, 0))
            subtotal = precio * cantidad
            total += subtotal
            cantidad_campo = campo("Cantidad")
            cantidad_campo.value = str(cantidad)

            def actualizar(_, pid=str(producto_id), campo_cantidad=cantidad_campo):
                """Valida y aplica una nueva cantidad para una línea del carrito."""
                try:
                    nueva = int(campo_cantidad.value)
                except (TypeError, ValueError):
                    mensaje("La cantidad debe ser un número entero.", "error")
                    return
                datos = WebModel.products_for_cart([pid])
                disponible = int(datos[0][4]) if datos else 0
                if nueva < 1 or nueva > disponible:
                    mensaje("La cantidad debe estar entre 1 y el stock disponible.", "error")
                    return
                nuevo_carrito = dict(carrito_actual())
                nuevo_carrito[pid] = nueva
                guardar_carrito(nuevo_carrito)
                dibujar()

            def quitar(_, pid=str(producto_id)):
                """Retira una línea completa del carrito."""
                nuevo_carrito = dict(carrito_actual())
                nuevo_carrito.pop(pid, None)
                guardar_carrito(nuevo_carrito)
                dibujar()

            filas.append(
                ft.Container(
                    padding=14,
                    border=ft.Border.all(1, "#e1e7f0"),
                    bgcolor=ft.Colors.WHITE,
                    border_radius=12,
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(nombre, size=17, weight=ft.FontWeight.BOLD),
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE_OUTLINE,
                                        tooltip="Quitar producto",
                                        on_click=quitar,
                                    ),
                                ],
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            ),
                            ft.Row(
                                controls=[
                                    ft.Text(f"Precio: Bs {float(precio):,.2f} c/u"),
                                    ft.Text(f"Subtotal: Bs {float(subtotal):,.2f}",
                                            weight=ft.FontWeight.BOLD),
                                ],
                                wrap=True,
                                spacing=16,
                            ),
                            ft.Text(f"Cantidad disponible: {int(stock or 0)}"),
                            ft.Row(
                                controls=[
                                    ft.Container(content=cantidad_campo, width=140),
                                    boton("Actualizar", actualizar),
                                ],
                                wrap=True,
                                spacing=10,
                            ),
                        ],
                        spacing=8,
                    ),
                )
            )
        if not filas:
            filas = [ft.Text("Tu carrito está vacío.")]
        else:
            filas.append(ft.Text(f"Total estimado: Bs {float(total):,.2f}", size=20,
                                 weight=ft.FontWeight.BOLD))
            filas.append(boton("Continuar al pedido", lambda _: abrir("pedido"),
                               icono=ft.Icons.LOCAL_SHIPPING))
        return ft.Column(
            controls=[ft.Text("Mi carrito", size=28, weight=ft.FontWeight.BOLD), *filas],
            spacing=14,
        )

    def contenido_pedido():
        """Construye el formulario de entrega y confirmación del pedido."""
        # Esta segunda validacion protege tambien si se intenta abrir la pantalla por otra ruta.
        if not usuario_id():
            return contenedor_formulario(
                "Inicia sesión",
                [ft.Text("Solo los clientes registrados pueden crear pedidos."),
                 boton("Ingresar", lambda _: abrir("ingreso")),
                 boton("Crear cuenta", lambda _: abrir("registro"))],
            )
        if not carrito_actual():
            return ft.Column([ft.Text("Tu carrito está vacío."),
                              boton("Volver al catálogo", lambda _: abrir("catalogo"))])
        entrega = ft.Dropdown(
            label="¿Cómo recibirás el pedido?",
            options=[
                ft.DropdownOption(key="retiro", text="Retiro en tienda"),
                ft.DropdownOption(key="envio", text="Envío"),
            ],
        )
        destinatario = campo("Nombre de quien recibirá")
        destinatario.value = page.session.store.get("nombre_usuario") or ""
        telefono = campo("Teléfono de contacto (opcional)")
        ciudad = campo("Ciudad")
        zona = campo("Zona")
        calle = campo("Calle y número")
        referencia = campo("Referencia adicional (opcional)", multilinea=True)

        def confirmar(_):
            """Valida los datos, crea el pedido y limpia el carrito al finalizar."""
            if not usuario_id():
                mensaje("Inicia sesión para confirmar el pedido.", "error")
                return
            if entrega.value not in {"retiro", "envio"}:
                mensaje("Selecciona retiro o envío.", "error")
                return
            if not destinatario.value.strip():
                mensaje("Indica quién recibirá el pedido.", "error")
                return
            if entrega.value == "envio" and not all(
                (ciudad.value.strip(), zona.value.strip(), calle.value.strip())
            ):
                mensaje("Para envío completa ciudad, zona y calle.", "error")
                return
            lineas = [
                {"id_producto": producto_id, "cantidad": int(cantidad)}
                for producto_id, cantidad in carrito_actual().items()
            ]
            try:
                pedido_id = WebModel.create_order(
                    int(usuario_id()), entrega.value, destinatario.value.strip(),
                    telefono.value.strip() or None, ciudad.value.strip() or None,
                    zona.value.strip() or None, calle.value.strip() or None,
                    referencia.value.strip() or None, lineas,
                )
            except (psycopg2.Error, ValueError):
                mensaje("No se pudo crear el pedido; revisa el stock e inténtalo de nuevo.", "error")
                return
            guardar_carrito({})
            page.session.store.set("pedido_creado", pedido_id)
            mensaje(f"Pedido {pedido_id} creado y reservado. El pago será confirmado por la tienda.",
                    "success")
            abrir("catalogo")

        campos_envio = ft.Column([ciudad, zona, calle, referencia], spacing=10, visible=False)

        def cambiar_entrega(_):
            """Muestra u oculta los campos necesarios únicamente para envío."""
            campos_envio.visible = entrega.value == "envio"
            page.update()

        entrega.on_change = cambiar_entrega
        productos = WebModel.products_for_cart(list(carrito_actual().keys()))
        resumen = ft.Column(
            [ft.Text("Resumen del pedido", weight=ft.FontWeight.BOLD)]
            + [ft.Text(f"{p[1]} × {carrito_actual().get(p[0], 0)}") for p in productos]
        )
        return contenedor_formulario(
            "Confirmar pedido",
            [resumen, entrega, destinatario, telefono, campos_envio,
             ft.Text("El pedido quedará pendiente y reservará el stock. El pago se coordina con la tienda."),
             boton("Crear pedido", confirmar, icono=ft.Icons.CHECK_CIRCLE)],
        )

    def contenido_informacion():
        """Muestra datos de contacto ficticios para coordinar pedidos."""
        return ft.Container(
            width=680,
            padding=24,
            border=ft.Border.all(1, "#e1e7f0"),
            border_radius=14,
            bgcolor=ft.Colors.WHITE,
            content=ft.Column(
                controls=[
                    ft.Text("Información para clientes", size=26,
                            weight=ft.FontWeight.BOLD),
                    ft.Text("Puedes coordinar tu pedido y la entrega directamente con la tienda."),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.CHAT, color=COLOR_PRINCIPAL, size=28),
                            ft.Column(
                                controls=[
                                    ft.Text("WhatsApp", weight=ft.FontWeight.BOLD),
                                    ft.Text("+591 7000 0000 (número de ejemplo)"),
                                ],
                                spacing=4,
                            ),
                        ],
                        spacing=14,
                    ),
                    ft.Divider(),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.LOCATION_ON, color=COLOR_PRINCIPAL, size=28),
                            ft.Column(
                                controls=[
                                    ft.Text("Ubicación", weight=ft.FontWeight.BOLD),
                                    ft.Text("Calle 2, Zona Central, Santa Cruz, Bolivia"),
                                ],
                                spacing=4,
                            ),
                        ],
                        spacing=14,
                    ),
                    ft.Container(
                        padding=12,
                        border_radius=8,
                        bgcolor="#fff5df",
                        content=ft.Text(
                            "El teléfono y la dirección son datos de ejemplo. "
                            "Reemplázalos por los datos reales del negocio antes de presentarlo."
                        ),
                    ),
                ],
                spacing=16,
            ),
        )
    def dibujar():
        """Redibuja la página con una navegación corta y la pantalla elegida."""
        pantalla = page.session.store.get("pantalla") or "catalogo"
        nombre = page.session.store.get("nombre_usuario")
        cantidad_carrito = sum(int(c) for c in carrito_actual().values())
        estilo_navegacion = ft.ButtonStyle(color=ft.Colors.WHITE)
        acciones = [
            ft.TextButton("Catálogo", on_click=lambda _: abrir("catalogo"), style=estilo_navegacion),
            ft.TextButton("Información", on_click=lambda _: abrir("informacion"), style=estilo_navegacion),
            ft.TextButton(f"Carrito ({cantidad_carrito})", on_click=lambda _: abrir("carrito"), style=estilo_navegacion),
        ]
        if nombre:
            acciones.extend([
                ft.Text(f"Hola, {nombre}", size=14),
                ft.TextButton("Salir", on_click=lambda _: cerrar_sesion(), style=estilo_navegacion),
            ])
        else:
            acciones.append(ft.TextButton("Ingresar", on_click=lambda _: abrir("ingreso"), style=estilo_navegacion))

        page.appbar = ft.AppBar(
            leading=ft.Icon(ft.Icons.STOREFRONT, color=ft.Colors.WHITE),
            title=ft.Text("TecnoTienda", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
            bgcolor=COLOR_PRINCIPAL,
            actions=acciones,
        )
        page.clean()
        cuerpo = {
            "catalogo": contenido_catalogo,
            "ingreso": contenido_ingreso,
            "registro": contenido_registro,
            "carrito": contenido_carrito,
            "pedido": contenido_pedido,
            "informacion": contenido_informacion,
        }.get(pantalla, contenido_catalogo)()

        elementos = []
        if estado["mensaje"]:
            color = "#a32626" if estado["tipo"] == "error" else COLOR_PRINCIPAL
            elementos.append(
                ft.Container(
                    padding=12,
                    border=ft.OutlineInputBorder(border_radius=10),
                    bgcolor="#fff2f0" if estado["tipo"] == "error" else "#eaf1ff",
                    content=ft.Text(estado["mensaje"], color=color),
                )
            )
        elementos.append(cuerpo)
        page.add(
            ft.Container(
                padding=24,
                content=ft.Column(
                    controls=elementos,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=20,
                ),
            )
        )

    def cerrar_sesion():
        """Elimina solo los datos de cuenta; conserva el carrito de la sesión."""
        page.session.store.remove("usuario_id")
        page.session.store.remove("nombre_usuario")
        estado["mensaje"] = "Sesión cerrada."
        dibujar()

    # El catálogo público es la primera pantalla de todos los visitantes.
    dibujar()


# Exporta la interfaz como aplicacion ASGI para que Uvicorn controle su cierre.
# Asi Ctrl+C desde VS Code termina el servidor sin la carrera de cierre interno de Flet.
app = ft.run(main, export_asgi_app=True)
