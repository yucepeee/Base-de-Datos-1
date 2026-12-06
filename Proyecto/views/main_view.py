"""Implementación Python del proyecto de base de datos."""

import tkinter as tk
from decimal import Decimal
from tkinter import messagebox, ttk
from typing import Any, Callable, Optional

from controllers.app_controller import AppController
from models.db_connector import DatabaseConnector
from views.forms import ask_form


class MainView:
    """Interfaz gráfica administrativa de escritorio para gestionar la tienda."""

    def __init__(self, controller: AppController):
        """Inicializa los datos internos y prepara los componentes de la clase."""
        self.controller = controller
        self.root = tk.Tk()
        self.root.title("E-Commerce | Administracion")
        self.root.geometry("1240x760+120+20")
        self.root.minsize(980, 620)
        self.root.configure(bg="#edf2f6")
        self._configure_style()
        self._search_vars: dict[str, tk.StringVar] = {}
        self._trees: dict[str, ttk.Treeview] = {}
        self._pages: dict[str, ttk.Frame] = {}
        self._build_header()
        self._build_tabs()
        self._build_status_bar()
        self.root.protocol("WM_DELETE_WINDOW", self._close_application)
        self.refresh_all()

    def _configure_style(self) -> None:
        """Configura la apariencia visual de los controles de Tkinter."""
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#edf2f6")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#edf2f6", foreground="#243746")
        style.configure("Title.TFrame", background="#18354a")
        style.configure("Title.TLabel", background="#18354a", foreground="#ffffff",
                         font=("Segoe UI", 17, "bold"))
        style.configure("Subtitle.TLabel", background="#18354a", foreground="#dce7ef",
                         font=("Segoe UI", 9))
        style.configure("TButton", font=("Segoe UI", 9), padding=(12, 7))
        style.configure("Accent.TButton", background="#18836b", foreground="#ffffff")
        style.map("Accent.TButton", background=[("active", "#126d59")])
        style.configure("TNotebook", background="#edf2f6", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 10),
                         font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", "#ffffff"), ("!selected", "#dce5ec")],
                  foreground=[("selected", "#18354a"), ("!selected", "#435766")])
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff",
                         foreground="#263946", rowheight=29, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#dce5ec", foreground="#18354a",
                         font=("Segoe UI", 9, "bold"), padding=(7, 8))
        style.map("Treeview", background=[("selected", "#b9d8e4")])

    def _build_header(self) -> None:
        """Construye el encabezado y el indicador de conexión de la aplicación."""
        header = ttk.Frame(self.root, padding=(22, 15), style="Title.TFrame")
        header.pack(fill="x")
        left = ttk.Frame(header, style="Title.TFrame")
        left.pack(side="left")
        ttk.Label(left, text="E-COMMERCE", style="Title.TLabel").pack(anchor="w")
        ttk.Label(left, text="Panel administrativo", style="Subtitle.TLabel").pack(anchor="w")
        self.connection_label = ttk.Label(
            header, text="Comprobando conexion...", style="Subtitle.TLabel"
        )
        self.connection_label.pack(side="right")

    def _build_status_bar(self) -> None:
        """Crea la barra inferior que muestra el estado de las operaciones."""
        self.status_var = tk.StringVar(value="Listo")
        footer = ttk.Frame(self.root, padding=(16, 7))
        footer.pack(fill="x", side="bottom")
        ttk.Label(footer, textvariable=self.status_var).pack(side="left")
        ttk.Label(footer, text="Moneda: BOB").pack(side="right")

    def _build_tabs(self) -> None:
        """Construye las pestañas, tablas y acciones administrativas principales."""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=14, pady=(10, 8))
        self._add_table_tab("Ventas", "sales", [
            ("sale", "Venta", 75), ("order", "Pedido", 75), ("date", "Confirmada", 155),
            ("ci", "CI cliente", 100), ("recipient", "Destinatario", 190),
            ("payment", "Pago", 100), ("total", "Total (BOB)", 110),
        ])
        self._add_table_tab("Inventario", "inventory", [
            ("id", "Codigo", 95), ("name", "Producto", 230), ("price", "Precio (BOB)", 105),
            ("physical", "Fisico", 70), ("reserved", "Reservado", 80),
            ("available", "Disponible", 85), ("importer", "Importadora", 165),
            ("mode", "Modalidad", 140), ("source", "Origen", 100), ("active", "Activo", 65),
        ])
        self._add_table_tab("Clientes", "clients", [
            ("ci", "CI", 130), ("name", "Nombre", 290), ("phone", "Telefono", 170),
        ])
        self._build_suppliers_tab()
        self._add_table_tab("Pedidos", "orders", [
            ("id", "Pedido", 75), ("date", "Fecha", 155), ("state", "Estado", 95),
            ("delivery", "Entrega", 85), ("client", "Cliente", 190),
            ("recipient", "Destinatario", 180), ("total", "Total (BOB)", 110),
            ("payment", "Pago", 80), ("tracking", "Seguimiento", 145),
        ])
        self._add_table_tab("Agentes", "agents", [
            ("ci", "CI", 120), ("number", "Numero", 90), ("name", "Nombre", 240),
            ("phone", "Telefono", 140), ("city", "Ciudad", 160),
        ])
        self._build_info_tab()
        self._add_actions("sales", [("Ver detalle", self._show_selected_sale)])
        self._add_actions("inventory", [
            ("Nuevo producto", self._new_product),
            ("Editar producto", self._edit_product),
            ("Activar / desactivar", self._toggle_product),
        ])
        self._add_actions("clients", [
            ("Nuevo cliente", self._new_client),
            ("Editar cliente", self._edit_client),
        ])
        self._add_actions("agents", [
            ("Nuevo agente", self._new_agent), ("Editar agente", self._edit_agent),
        ])
        self._add_actions("orders", [
            ("Ver detalle", self._show_selected_order),
            ("Confirmar pago", self._confirm_selected_order),
            ("Cancelar pedido", self._cancel_selected_order),
            ("Asignar envio", self._assign_selected_shipment),
        ])

    def _add_table_tab(self, title: str, key: str, columns: list[tuple[str, str, int]]) -> None:
        """Agrega una pestaña con barra de búsqueda y tabla dinámica."""
        page = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(page, text=title)
        self._pages[key] = page
        toolbar = ttk.Frame(page)
        toolbar.pack(fill="x", pady=(0, 10))
        search_var = tk.StringVar()
        self._search_vars[key] = search_var
        entry = ttk.Entry(toolbar, textvariable=search_var, width=38)
        entry.pack(side="left")
        entry.bind("<Return>", lambda _event, item=key: self._refresh_key(item))
        ttk.Button(toolbar, text="Buscar", command=lambda item=key: self._refresh_key(item)).pack(side="left", padx=8)
        ttk.Button(toolbar, text="Actualizar", command=lambda item=key: self._refresh_key(item)).pack(side="left")
        self._trees[key] = self._make_table(page, columns)

    def _make_table(self, parent: tk.Misc, columns: list[tuple[str, str, int]]) -> ttk.Treeview:
        """Crea una tabla con encabezados, desplazadores y ajuste de columnas."""
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)
        keys = [column[0] for column in columns]
        tree = ttk.Treeview(frame, columns=keys, show="headings", selectmode="browse")
        for key, label, width in columns:
            tree.heading(key, text=label)
            tree.column(key, width=width, minwidth=60, anchor="w")
        vertical = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        horizontal = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        return tree

    def _add_actions(self, key: str, actions: list[tuple[str, Callable[[], None]]]) -> None:
        """Añade botones de acciones a la página indicada."""
        bar = ttk.Frame(self._pages[key])
        bar.pack(fill="x", pady=(10, 0))
        for label, command in actions:
            style = "Accent.TButton" if label.startswith("Nuevo ") else "TButton"
            ttk.Button(bar, text=label, command=command, style=style).pack(side="left", padx=(0, 8))

    def _build_suppliers_tab(self) -> None:
        """Construye las pestañas para administrar importadoras y páginas de origen."""
        page = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(page, text="Proveedores")
        inner = ttk.Notebook(page)
        inner.pack(fill="both", expand=True)
        for key, title, columns, actions in (
            ("importers", "Importadoras", [
                ("id", "ID", 65), ("name", "Importadora", 240), ("phone", "Telefono", 130),
                ("notes", "Observaciones", 320), ("modes", "Modalidades", 250),
            ], [("Nueva importadora", self._new_importer), ("Editar importadora", self._edit_importer)]),
            ("pages", "Paginas de origen", [
                ("id", "ID", 65), ("brand", "Marca", 150),
                ("model", "Modelo / catalogo", 220), ("url", "Pagina web", 520),
            ], [("Nueva pagina", self._new_page), ("Editar pagina", self._edit_page)]),
        ):
            subpage = ttk.Frame(inner, padding=10)
            inner.add(subpage, text=title)
            self._pages[key] = subpage
            toolbar = ttk.Frame(subpage)
            toolbar.pack(fill="x", pady=(0, 8))
            self._search_vars[key] = tk.StringVar()
            entry = ttk.Entry(toolbar, textvariable=self._search_vars[key], width=38)
            entry.pack(side="left")
            entry.bind("<Return>", lambda _event, item=key: self._refresh_key(item))
            ttk.Button(toolbar, text="Buscar", command=lambda item=key: self._refresh_key(item)).pack(side="left", padx=8)
            ttk.Button(toolbar, text="Actualizar", command=lambda item=key: self._refresh_key(item)).pack(side="left")
            self._trees[key] = self._make_table(subpage, columns)
            bar = ttk.Frame(subpage)
            bar.pack(fill="x", pady=(8, 0))
            for label, command in actions:
                ttk.Button(bar, text=label, command=command).pack(side="left", padx=(0, 8))

    def _build_info_tab(self) -> None:
        """Crea el panel con las métricas generales de la tienda."""
        page = ttk.Frame(self.notebook, padding=18)
        self.notebook.add(page, text="Informacion")
        ttk.Label(page, text="Resumen de la tienda",
                  font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0, 14))
        cards = ttk.Frame(page)
        cards.pack(fill="x")
        self._metric_labels: dict[str, ttk.Label] = {}
        metrics = [
            ("productos_activos", "Productos activos"),
            ("clientes", "Clientes"),
            ("pedidos_pendientes", "Pedidos pendientes"),
            ("ventas", "Ventas registradas"),
            ("ingresos_bob", "Ingresos registrados (BOB)"),
        ]
        for index, (key, label) in enumerate(metrics):
            card = ttk.Frame(cards, padding=16, style="Card.TFrame")
            card.grid(row=index // 3, column=index % 3, sticky="nsew", padx=6, pady=6)
            ttk.Label(card, text=label, background="#ffffff").pack(anchor="w")
            value = ttk.Label(card, text="—", background="#ffffff",
                              foreground="#18354a", font=("Segoe UI", 19, "bold"))
            value.pack(anchor="w", pady=(7, 0))
            self._metric_labels[key] = value
            cards.columnconfigure(index % 3, weight=1)
        ttk.Button(page, text="Actualizar resumen", command=self._refresh_dashboard).pack(anchor="w", pady=12)


    def refresh_all(self) -> None:
        """Comprueba la conexión y actualiza todas las tablas y el resumen."""
        try:
            info = DatabaseConnector.healthcheck()
            self.connection_label.configure(
                text=f"Conectado a {info['database']} | PostgreSQL {info['server_version']}"
            )
        except Exception as exc:
            self.connection_label.configure(text="Sin conexion a PostgreSQL")
            self.status_var.set("Revisa la configuracion local en .env")
            messagebox.showerror(
                "No se pudo conectar",
                "Revisa DB_HOST, DB_PORT, DB_NAME, DB_USER y DB_PASSWORD en .env.\n\n"
                f"Detalle: {exc}",
                parent=self.root,
            )
            return
        for key in ("sales", "inventory", "clients", "importers", "pages", "orders", "agents"):
            self._refresh_key(key, show_error=False)
        self._refresh_dashboard()
        self.status_var.set("Datos actualizados")

    def _refresh_key(self, key: str, show_error: bool = True) -> None:
        """Carga desde el modelo los registros que corresponden a una sección."""
        try:
            term = self._search_vars[key].get()
            queries = {
                "sales": lambda: self.controller.admin.list_sales(term),
                "inventory": lambda: self.controller.admin.list_inventory(term),
                "clients": lambda: self.controller.admin.list_clients(term),
                "importers": lambda: self.controller.admin.list_importadoras(term),
                "pages": lambda: self.controller.admin.list_pages(term),
                "orders": lambda: self.controller.admin.list_orders(term),
                "agents": lambda: self.controller.admin.list_agents(term),
            }
            rows = queries[key]()
            tree = self._trees[key]
            tree.delete(*tree.get_children())
            for row in rows:
                tree.insert("", "end", values=tuple(self._display(value) for value in row))
        except Exception as exc:
            self.status_var.set(f"No se pudo actualizar {key}")
            if show_error:
                messagebox.showerror("Error al cargar datos", str(exc), parent=self.root)

    def _refresh_dashboard(self) -> None:
        """Consulta y muestra las métricas resumidas de la tienda."""
        try:
            values = self.controller.admin.dashboard()
            for key, label in self._metric_labels.items():
                value = values.get(key, 0)
                if key == "ingresos_bob":
                    value = f"Bs {Decimal(value):,.2f}"
                label.configure(text=str(value))
        except Exception as exc:
            self.status_var.set("No se pudo actualizar el resumen")
            messagebox.showerror("Error", str(exc), parent=self.root)

    @staticmethod
    def _display(value: Any) -> str:
        """Convierte valores de la base de datos a texto legible en la interfaz."""
        if value is None:
            return ""
        if isinstance(value, bool):
            return "Si" if value else "No"
        return str(value)

    def _run_action(
        self,
        action: Callable[[], None],
        refresh_keys: tuple[str, ...],
        success_message: str,
    ) -> None:
        """Ejecuta una acción y actualiza las secciones asociadas al finalizar."""
        try:
            action()
            for key in refresh_keys:
                if key == "dashboard":
                    self._refresh_dashboard()
                else:
                    self._refresh_key(key, show_error=False)
            self.status_var.set(success_message)
        except Exception as exc:
            messagebox.showerror(
                "No se pudo completar la operacion", str(exc), parent=self.root
            )
            self.status_var.set("La operacion no se completo")

    def _selected(self, key: str, description: str) -> Optional[tuple[str, ...]]:
        """Obtiene la fila seleccionada en una tabla o solicita una selección."""
        tree = self._trees[key]
        selection = tree.selection()
        if not selection:
            messagebox.showinfo(
                "Seleccion requerida",
                f"Selecciona {description} en la tabla.",
                parent=self.root,
            )
            return None
        return tuple(tree.item(selection[0], "values"))

    def _product_form(self, original_id: Optional[str] = None) -> None:
        """Abre el formulario para crear o editar un producto."""
        record = self.controller.admin.get_product(original_id) if original_id else None
        if original_id and not record:
            messagebox.showerror("Producto no encontrado", "Actualiza la tabla e intenta otra vez.", parent=self.root)
            return
        import_options, page_options = self.controller.admin.list_product_source_options()
        importer_choices = [
            (f"{name} | {mode}", (importer_id, mode))
            for importer_id, name, mode in import_options
        ]
        page_choices = [(f"{brand} | {url}", page_id) for page_id, brand, url in page_options]
        if not importer_choices or not page_choices:
            messagebox.showwarning(
                "Faltan datos de origen",
                "Registra una importadora con modalidad y una pagina de origen antes de crear productos.",
                parent=self.root,
            )
            return
        fields = []
        if original_id is None:
            fields.append({"key": "product_id", "label": "Codigo", "required": True})
        fields.extend([
            {"key": "name", "label": "Nombre", "value": record[1] if record else "", "required": True},
            {"key": "details", "label": "Caracteristicas", "value": record[2] if record else ""},
            {"key": "price", "label": "Precio (BOB)", "value": record[3] if record else "", "required": True},
            {"key": "stock", "label": "Stock fisico", "value": record[4] if record else 0, "required": True},
            {
                "key": "importer",
                "label": "Importadora y modalidad",
                "choices": importer_choices,
                "value": (record[5], record[6]) if record else importer_choices[0][1],
                "required": True,
            },
            {
                "key": "page_id",
                "label": "Pagina de origen",
                "choices": page_choices,
                "value": record[7] if record else page_choices[0][1],
                "required": True,
            },
        ])
        form = ask_form(
            self.root, "Editar producto" if original_id else "Nuevo producto",
            fields, width=620,
        )
        if not form:
            return
        importer_id, mode = form["importer"]
        product_id = form.get("product_id", original_id)
        self._run_action(
            lambda: self.controller.admin.save_product(
                product_id, form["name"], form["details"], form["price"],
                form["stock"], importer_id, mode, form["page_id"],
                original_id=original_id,
            ),
            ("inventory", "dashboard"),
            "Producto guardado",
        )

    def _new_product(self) -> None:
        """Inicia el proceso de creación de un nuevo producto."""
        self._product_form()

    def _edit_product(self) -> None:
        """Obtiene el producto seleccionado y abre su formulario de edición."""
        row = self._selected("inventory", "un producto")
        if row:
            self._product_form(row[0])

    def _toggle_product(self) -> None:
        """Solicita confirmación y cambia el estado activo del producto."""
        row = self._selected("inventory", "un producto")
        if not row:
            return
        product_id, active = row[0], row[9] == "Si"
        action = "desactivar" if active else "activar"
        if messagebox.askyesno(
            "Cambiar estado", f"Deseas {action} el producto {product_id}?",
            parent=self.root,
        ):
            self._run_action(
                lambda: self.controller.admin.set_product_active(product_id, not active),
                ("inventory", "dashboard"), ("Producto desactivado" if active else "Producto activado"),
            )

    def _client_form(self, original_ci: Optional[str] = None) -> None:
        """Abre el formulario para crear o editar un cliente."""
        record = None
        if original_ci:
            rows = self.controller.admin.list_clients(original_ci)
            record = next((row for row in rows if row[0] == original_ci), None)
        if original_ci and not record:
            messagebox.showerror("Cliente no encontrado", "Actualiza la tabla e intenta otra vez.", parent=self.root)
            return
        form = ask_form(
            self.root, "Editar cliente" if original_ci else "Nuevo cliente",
            [
                {"key": "ci", "label": "CI", "value": record[0] if record else "", "required": True},
                {"key": "name", "label": "Nombre completo", "value": record[1] if record else "", "required": True},
                {"key": "phone", "label": "Telefono", "value": record[2] if record else "", "required": True},
            ],
        )
        if not form:
            return
        self._run_action(
            lambda: self.controller.admin.save_client(
                form["ci"], form["name"], form["phone"], original_ci=original_ci
            ),
            ("clients", "orders", "dashboard"), "Cliente guardado",
        )

    def _new_client(self) -> None:
        """Inicia el proceso de creación de un nuevo cliente."""
        self._client_form()

    def _edit_client(self) -> None:
        """Obtiene el cliente seleccionado y abre su formulario de edición."""
        row = self._selected("clients", "un cliente")
        if row:
            self._client_form(row[0])

    def _importer_form(self, importer_id: Optional[int] = None) -> None:
        """Abre el formulario para crear o editar una importadora."""
        record = self.controller.admin.get_importadora(importer_id) if importer_id else None
        if importer_id and not record:
            messagebox.showerror("Importadora no encontrada", "Actualiza la tabla e intenta otra vez.", parent=self.root)
            return
        modes = [
            ("Minorista por peso", "minorista_peso"),
            ("Minorista por unidad", "minorista_unidad"),
            ("Mayorista por espacio", "mayorista_espacio"),
        ]
        form = ask_form(
            self.root, "Editar importadora" if importer_id else "Nueva importadora",
            [
                {"key": "name", "label": "Nombre", "value": record[1] if record else "", "required": True},
                {"key": "phone", "label": "Telefono", "value": record[2] if record else ""},
                {"key": "notes", "label": "Observaciones", "value": record[3] if record else ""},
                {"key": "modalities", "label": "Modalidades (seleccion multiple)",
                 "choices": modes, "value": record[4] if record else [],
                 "multiple": True, "required": True},
            ],
            width=540,
        )
        if not form:
            return
        self._run_action(
            lambda: self.controller.admin.save_importadora(
                form["name"], form["phone"], form["notes"],
                form["modalities"], importer_id=importer_id,
            ),
            ("importers", "inventory", "dashboard"), "Importadora guardada",
        )

    def _new_importer(self) -> None:
        """Inicia el proceso de creación de una nueva importadora."""
        self._importer_form()

    def _edit_importer(self) -> None:
        """Obtiene la importadora seleccionada y abre su edición."""
        row = self._selected("importers", "una importadora")
        if row:
            self._importer_form(int(row[0]))

    def _page_form(self, page_id: Optional[int] = None) -> None:
        """Abre el formulario para crear o editar una página de origen."""
        record = None
        if page_id is not None:
            record = next((row for row in self.controller.admin.list_pages() if row[0] == page_id), None)
        if page_id is not None and not record:
            messagebox.showerror("Pagina no encontrada", "Actualiza la tabla e intenta otra vez.", parent=self.root)
            return
        form = ask_form(
            self.root, "Editar pagina de origen" if page_id is not None else "Nueva pagina de origen",
            [
                {"key": "brand", "label": "Marca", "value": record[1] if record else "", "required": True},
                {"key": "model", "label": "Modelo / catalogo", "value": record[2] if record else ""},
                {"key": "url", "label": "URL", "value": record[3] if record else "", "required": True},
            ],
            width=600,
        )
        if not form:
            return
        self._run_action(
            lambda: self.controller.admin.save_page(
                form["brand"], form["model"], form["url"], page_id=page_id
            ),
            ("pages", "inventory", "dashboard"), "Pagina de origen guardada",
        )

    def _new_page(self) -> None:
        """Inicia el proceso de creación de una nueva página de origen."""
        self._page_form()

    def _edit_page(self) -> None:
        """Obtiene la página seleccionada y abre su edición."""
        row = self._selected("pages", "una pagina")
        if row:
            self._page_form(int(row[0]))


    def _agent_form(self, original_ci: Optional[str] = None) -> None:
        """Abre el formulario para crear o editar un agente de envío."""
        record = None
        if original_ci:
            record = next((row for row in self.controller.admin.list_agents(original_ci) if row[0] == original_ci), None)
        if original_ci and not record:
            messagebox.showerror("Agente no encontrado", "Actualiza la tabla e intenta otra vez.", parent=self.root)
            return
        form = ask_form(
            self.root, "Editar agente" if original_ci else "Nuevo agente",
            [
                {"key": "ci", "label": "CI", "value": record[0] if record else "", "required": True},
                {"key": "number", "label": "Numero interno", "value": record[1] if record else "", "required": True},
                {"key": "name", "label": "Nombre", "value": record[2] if record else "", "required": True},
                {"key": "phone", "label": "Telefono", "value": record[3] if record else ""},
                {"key": "city", "label": "Ciudad", "value": record[4] if record else "", "required": True},
            ],
        )
        if not form:
            return
        self._run_action(
            lambda: self.controller.admin.save_agent(
                form["ci"], form["number"], form["name"], form["phone"],
                form["city"], original_ci=original_ci,
            ),
            ("agents", "orders"), "Agente guardado",
        )

    def _new_agent(self) -> None:
        """Inicia el proceso de creación de un nuevo agente."""
        self._agent_form()

    def _edit_agent(self) -> None:
        """Obtiene el agente seleccionado y abre su edición."""
        row = self._selected("agents", "un agente")
        if row:
            self._agent_form(row[0])
    def _show_details(self, order_id: int, title: str) -> None:
        """Muestra una ventana con el detalle de una venta o pedido."""
        try:
            rows = self.controller.admin.order_details(order_id)
        except Exception as exc:
            messagebox.showerror("Error", str(exc), parent=self.root)
            return
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("720x380")
        dialog.transient(self.root)
        ttk.Label(
            dialog, text=f"Detalle del pedido {order_id}",
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w", padx=16, pady=(16, 10))
        tree = self._make_table(dialog, [
            ("id", "Codigo", 100), ("name", "Producto", 250),
            ("qty", "Cantidad", 90), ("price", "Precio unitario (BOB)", 130),
            ("subtotal", "Subtotal (BOB)", 130),
        ])
        for row in rows:
            tree.insert("", "end", values=tuple(self._display(value) for value in row))
        ttk.Button(dialog, text="Cerrar", command=dialog.destroy).pack(
            anchor="e", padx=16, pady=12
        )

    def _show_selected_sale(self) -> None:
        """Obtiene la venta seleccionada y muestra su detalle."""
        row = self._selected("sales", "una venta")
        if row:
            self._show_details(int(row[1]), "Detalle de venta")

    def _show_selected_order(self) -> None:
        """Obtiene el pedido seleccionado y muestra sus productos."""
        row = self._selected("orders", "un pedido")
        if row:
            self._show_details(int(row[0]), "Detalle de pedido")

    def _confirm_selected_order(self) -> None:
        """Confirma el pago del pedido seleccionado mediante el modelo."""
        row = self._selected("orders", "un pedido")
        if not row:
            return
        order_id, state = int(row[0]), row[2]
        if state != "pendiente":
            messagebox.showinfo(
                "Pedido no pendiente", "Solo se puede confirmar un pedido pendiente.",
                parent=self.root,
            )
            return
        if not messagebox.askyesno(
            "Confirmar pago",
            "Confirma esta venta solo despues de verificar que recibiste el pago.\n"
            "El stock fisico se descontara al confirmar.",
            parent=self.root,
        ):
            return
        form = ask_form(
            self.root,
            "Registrar medio de pago",
            [{
                "key": "medio_pago", "label": "Medio de pago",
                "choices": [("Efectivo", "efectivo"), ("QR", "qr")],
                "required": True,
            }],
            width=420,
        )
        if not form:
            return
        self._run_action(
            lambda: self.controller.confirm_sale(order_id, form["medio_pago"]),
            ("orders", "sales", "inventory", "dashboard"),
            f"Venta del pedido {order_id} confirmada",
        )

    def _cancel_selected_order(self) -> None:
        """Cancela el pedido seleccionado después de confirmar la acción."""
        row = self._selected("orders", "un pedido")
        if not row:
            return
        order_id, state = int(row[0]), row[2]
        if state != "pendiente":
            messagebox.showinfo(
                "Pedido no pendiente", "Solo se puede cancelar un pedido pendiente.",
                parent=self.root,
            )
            return
        if messagebox.askyesno(
            "Cancelar pedido",
            f"Cancelar el pedido {order_id} y liberar su reserva de stock?",
            parent=self.root,
        ):
            self._run_action(
                lambda: self.controller.cancel_order(order_id),
                ("orders", "inventory", "dashboard"),
                f"Pedido {order_id} cancelado",
            )

    def _assign_selected_shipment(self) -> None:
        """Solicita agente y código y asigna el envío al pedido seleccionado."""
        row = self._selected("orders", "un pedido")
        if not row:
            return
        order_id = int(row[0])
        if row[8]:
            messagebox.showinfo(
                "Envio ya asignado",
                "Este pedido ya tiene un codigo de seguimiento registrado.",
                parent=self.root,
            )
            return
        if row[3] != "envio" or row[2] != "vendido":
            messagebox.showinfo(
                "Envio no disponible",
                "El pedido debe estar vendido y tener tipo de entrega envio.",
                parent=self.root,
            )
            return
        agents = self.controller.admin.list_agents()
        if not agents:
            messagebox.showwarning(
                "Sin agentes", "Registra un agente antes de asignar un envio.",
                parent=self.root,
            )
            return
        form = ask_form(
            self.root,
            "Asignar envio",
            [
                {
                    "key": "agent_ci", "label": "Agente",
                    "choices": [(f"{row[0]} - {row[2]}", row[0]) for row in agents],
                    "required": True,
                },
                {"key": "tracking", "label": "Codigo de seguimiento", "required": True},
            ],
        )
        if not form:
            return
        self._run_action(
            lambda: self.controller.admin.assign_shipment(
                order_id, form["agent_ci"], form["tracking"]
            ),
            ("orders",),
            f"Envio asignado al pedido {order_id}",
        )

    def _close_application(self) -> None:
        """Cierra el pool de base de datos y finaliza la aplicación."""
        try:
            DatabaseConnector.close_pool()
        finally:
            self.root.destroy()

    def run(self) -> None:
        """Inicia el ciclo principal de eventos de la interfaz gráfica."""
        self.root.mainloop()




