import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import customtkinter as ctk
from tkinter import messagebox, ttk
from db_connector import DatabaseConnector
from modelos import Producto, Cliente, Compra, Envio, Reporte

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class EcommerceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("TechStore - E-Commerce")
        self.geometry("1200x740+120+20")

        # Estado de sesión: (ci, nombre_destinatario, telefono)
        self.cliente_actual = None

        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ================= 1. HEADER =================
        self.frame_header = ctk.CTkFrame(self, height=70, corner_radius=0, fg_color="transparent")
        self.frame_header.grid(row=0, column=0, sticky="ew", padx=20, pady=(15, 10))
        self.frame_header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            self.frame_header,
            text="TechStore",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#ff6600"
        ).grid(row=0, column=0, padx=(0, 20))

        self.entry_busqueda = ctk.CTkEntry(
            self.frame_header,
            placeholder_text="Buscar por nombre o código (ej. celular, audífono, PROD-001)...",
            height=40
        )
        self.entry_busqueda.grid(row=0, column=1, sticky="ew", padx=8)
        self.entry_busqueda.bind("<Return>", lambda event: self.buscar_productos())

        ctk.CTkButton(
            self.frame_header, text="🔍 Buscar", width=95, height=40,
            fg_color="#ff6600", hover_color="#cc5200", command=self.buscar_productos
        ).grid(row=0, column=2, padx=5)

        self.btn_pedidos = ctk.CTkButton(
            self.frame_header, text="📦 Mis Pedidos", width=120, height=40,
            fg_color=("gray85", "gray25"), text_color=("black", "white"),
            command=self.abrir_mis_pedidos
        )
        self.btn_pedidos.grid(row=0, column=3, padx=5)

        self.btn_admin = ctk.CTkButton(
            self.frame_header, text="⚙️ Admin", width=95, height=40,
            fg_color=("gray85", "gray25"), text_color=("black", "white"),
            command=self.abrir_panel_admin
        )
        self.btn_admin.grid(row=0, column=4, padx=5)

        self.btn_login = ctk.CTkButton(
            self.frame_header, text="👤 Iniciar Sesión", width=150, height=40,
            fg_color="transparent", border_width=2, text_color=("black", "white"),
            command=self.abrir_login
        )
        self.btn_login.grid(row=0, column=5, padx=(5, 0))

        # ================= 2. PESTAÑAS DE CATEGORÍAS =================
        self.categorias = ["Todos", "Celular", "Audífono", "Micrófono", "Parlante"]
        self.tabs_categoria = ctk.CTkSegmentedButton(
            self, values=self.categorias, command=self.filtrar_categoria
        )
        self.tabs_categoria.grid(row=1, column=0, pady=(0, 12), padx=20)
        self.tabs_categoria.set("Todos")

        # ================= 3. VITRINA DE PRODUCTOS =================
        self.frame_productos = ctk.CTkScrollableFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_productos.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.frame_productos.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.cargar_productos_ui()

    # ---------- BÚSQUEDA Y CATÁLOGO ----------
    def filtrar_categoria(self, categoria):
        self.entry_busqueda.delete(0, "end")
        filtro = "" if categoria == "Todos" else categoria
        self.cargar_productos_ui(busqueda=filtro)

    def buscar_productos(self):
        texto = self.entry_busqueda.get().strip()
        self.tabs_categoria.set("Todos")
        self.cargar_productos_ui(busqueda=texto)

    def cargar_productos_ui(self, busqueda=""):
        for widget in self.frame_productos.winfo_children():
            widget.destroy()

        try:
            productos_bd = Producto.obtener_catalogo(busqueda)
        except Exception as e:
            messagebox.showerror("Error de BD", f"No se pudo cargar el catálogo:\n{e}")
            return

        if not productos_bd:
            ctk.CTkLabel(
                self.frame_productos,
                text="No se encontraron productos para tu búsqueda.",
                font=ctk.CTkFont(size=16)
            ).grid(row=0, column=0, columnspan=4, pady=50)
            return

        fila, columna = 0, 0
        for row in productos_bd:
            prod = {
                "id": row[0],
                "nombre": row[1],
                "precio": float(row[2]),
                "stock": int(row[3]),
                "caracteristicas": row[4],
                "importadora": row[5],
                "origen": row[6],
            }
            self.crear_tarjeta_producto(prod, fila, columna)
            columna += 1
            if columna > 3:
                columna = 0
                fila += 1

    def crear_tarjeta_producto(self, producto, fila, columna):
        tarjeta = ctk.CTkFrame(self.frame_productos, corner_radius=12, fg_color=("gray92", "gray17"))
        tarjeta.grid(row=fila, column=columna, padx=10, pady=10, sticky="nsew")

        ctk.CTkLabel(
            tarjeta, text=f"📦\n{producto['id']}", width=170, height=110,
            fg_color=("gray82", "gray25"), corner_radius=10, font=ctk.CTkFont(size=13, weight="bold")
        ).pack(pady=(15, 8), padx=15)

        ctk.CTkLabel(
            tarjeta, text=producto["nombre"], font=ctk.CTkFont(size=14, weight="bold"), wraplength=180
        ).pack(pady=(0, 4), padx=10)

        ctk.CTkLabel(
            tarjeta, text=f"{producto['origen']} • {producto['importadora']}",
            font=ctk.CTkFont(size=11), text_color="gray"
        ).pack(pady=(0, 4), padx=10)

        ctk.CTkLabel(
            tarjeta, text=f"${producto['precio']:.2f}",
            font=ctk.CTkFont(size=20, weight="bold"), text_color="#ff6600"
        ).pack(pady=(0, 2))

        color_stock = "green" if producto["stock"] > 5 else ("orange" if producto["stock"] > 0 else "red")
        ctk.CTkLabel(
            tarjeta, text=f"Stock: {producto['stock']}", font=ctk.CTkFont(size=12), text_color=color_stock
        ).pack(pady=(0, 10))

        frame_acciones = ctk.CTkFrame(tarjeta, fg_color="transparent")
        frame_acciones.pack(pady=(0, 15), padx=10)

        ctk.CTkButton(
            frame_acciones, text="Detalles", width=75, fg_color=("gray80", "gray30"),
            text_color=("black", "white"),
            command=lambda p=producto: self.abrir_detalle_producto(p)
        ).grid(row=0, column=0, padx=4)

        ctk.CTkButton(
            frame_acciones,
            text="Comprar" if producto["stock"] > 0 else "Agotado",
            width=95,
            state="normal" if producto["stock"] > 0 else "disabled",
            fg_color="#ff6600" if producto["stock"] > 0 else "gray",
            hover_color="#cc5200",
            command=lambda p=producto: self.abrir_detalle_producto(p)
        ).grid(row=0, column=1, padx=4)

    # ---------- DETALLE Y COMPRA (CALL registrar_compra) ----------
    def abrir_detalle_producto(self, producto):
        ventana = ctk.CTkToplevel(self)
        ventana.title(f"Detalle - {producto['nombre']}")
        ventana.geometry("460x420")
        ventana.grab_set()

        ctk.CTkLabel(ventana, text=producto["nombre"], font=ctk.CTkFont(size=20, weight="bold"), wraplength=400).pack(pady=(20, 5))
        ctk.CTkLabel(ventana, text=f"Código: {producto['id']} | Origen: {producto['origen']}", text_color="gray").pack()
        ctk.CTkLabel(ventana, text=f"Importadora: {producto['importadora']}", text_color="gray").pack(pady=(0, 10))
        ctk.CTkLabel(ventana, text=f"${producto['precio']:.2f}", font=ctk.CTkFont(size=24, weight="bold"), text_color="#ff6600").pack(pady=5)

        caja_desc = ctk.CTkTextbox(ventana, width=400, height=110)
        caja_desc.insert("1.0", producto["caracteristicas"])
        caja_desc.configure(state="disabled")
        caja_desc.pack(pady=10)

        frame_cant = ctk.CTkFrame(ventana, fg_color="transparent")
        frame_cant.pack(pady=10)
        ctk.CTkLabel(frame_cant, text=f"Cantidad (Stock: {producto['stock']}):").grid(row=0, column=0, padx=8)
        entry_cant = ctk.CTkEntry(frame_cant, width=70)
        entry_cant.insert(0, "1")
        entry_cant.grid(row=0, column=1)

        def confirmar():
            if not self.cliente_actual:
                messagebox.showwarning("Sesión requerida", "Debes iniciar sesión con tu CI antes de comprar.")
                ventana.destroy()
                self.abrir_login()
                return
            try:
                cantidad = int(entry_cant.get())
                if cantidad <= 0:
                    raise ValueError("La cantidad debe ser mayor a 0.")
                Compra.registrar(producto["id"], self.cliente_actual[0], cantidad)
                messagebox.showinfo("Compra Exitosa", f"Compraste {cantidad} ud(s). de {producto['nombre']}.")
                ventana.destroy()
                self.buscar_productos()
            except ValueError as ve:
                messagebox.showerror("Dato inválido", str(ve))
            except Exception as e:
                messagebox.showerror("Error Transaccional (PostgreSQL)", str(e))

        ctk.CTkButton(
            ventana, text="Confirmar Compra", fg_color="#ff6600", hover_color="#cc5200",
            height=40, command=confirmar
        ).pack(pady=15)

    # ---------- LOGIN Y REGISTRO DE CLIENTES ----------
    def abrir_login(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Cuenta de Cliente")
        ventana.geometry("400x360")
        ventana.grab_set()

        tabs = ctk.CTkTabview(ventana)
        tabs.pack(fill="both", expand=True, padx=15, pady=15)
        tab_in = tabs.add("Iniciar Sesión")
        tab_reg = tabs.add("Registrarse")

        # --- Pestaña Login ---
        ctk.CTkLabel(tab_in, text="Ingresa tu Cédula de Identidad (CI):").pack(pady=(20, 8))
        entry_ci = ctk.CTkEntry(tab_in, placeholder_text="Ej: 12345678", width=240)
        entry_ci.pack(pady=5)

        def hacer_login():
            ci = entry_ci.get().strip()
            if not ci:
                return
            cliente = Cliente.buscar_por_ci(ci)
            if cliente:
                self.cliente_actual = cliente
                self.btn_login.configure(text=f"👤 {cliente[1][:14]}")
                messagebox.showinfo("Bienvenido", f"Sesión iniciada como {cliente[1]} (CI: {cliente[0]})")
                ventana.destroy()
            else:
                messagebox.showerror("No encontrado", "Ese CI no está registrado. Puedes crearlo en la pestaña 'Registrarse'.")

        ctk.CTkButton(tab_in, text="Ingresar", fg_color="#ff6600", hover_color="#cc5200", command=hacer_login).pack(pady=20)

        # --- Pestaña Registro ---
        entry_reg_ci = ctk.CTkEntry(tab_reg, placeholder_text="CI (Ej: 9876543)", width=250)
        entry_reg_ci.pack(pady=(15, 8))
        entry_reg_nom = ctk.CTkEntry(tab_reg, placeholder_text="Nombre completo", width=250)
        entry_reg_nom.pack(pady=8)
        entry_reg_tel = ctk.CTkEntry(tab_reg, placeholder_text="Teléfono", width=250)
        entry_reg_tel.pack(pady=8)

        def hacer_registro():
            ci = entry_reg_ci.get().strip()
            nom = entry_reg_nom.get().strip()
            tel = entry_reg_tel.get().strip()
            if not (ci and nom and tel):
                messagebox.showwarning("Campos vacíos", "Completa todos los campos.")
                return
            try:
                Cliente.registrar(ci, nom, tel)
                self.cliente_actual = (ci, nom, tel)
                self.btn_login.configure(text=f"👤 {nom[:14]}")
                messagebox.showinfo("Cuenta creada", f"Bienvenido, {nom}.")
                ventana.destroy()
            except Exception as e:
                messagebox.showerror("Error al registrar", str(e))

        ctk.CTkButton(tab_reg, text="Crear Cuenta", fg_color="#ff6600", hover_color="#cc5200", command=hacer_registro).pack(pady=15)

    # ---------- MIS PEDIDOS (COMPRAS + ENVÍOS) ----------
    def abrir_mis_pedidos(self):
        if not self.cliente_actual:
            messagebox.showwarning("Sesión requerida", "Inicia sesión para ver tus compras y envíos.")
            self.abrir_login()
            return

        ventana = ctk.CTkToplevel(self)
        ventana.title(f"Pedidos de {self.cliente_actual[1]}")
        ventana.geometry("760x480")
        ventana.grab_set()

        tabs = ctk.CTkTabview(ventana)
        tabs.pack(fill="both", expand=True, padx=15, pady=15)
        tab_comp = tabs.add("Historial de Compras")
        tab_env = tabs.add("Mis Envíos")

        self._crear_tabla(
            tab_comp,
            ("ID Compra", "Producto", "Cantidad", "Precio Unit.", "Total"),
            Compra.historial_por_cliente(self.cliente_actual[0])
        )
        self._crear_tabla(
            tab_env,
            ("ID Envío", "Código Seguimiento", "Agente", "Ciudad"),
            Envio.obtener_por_cliente(self.cliente_actual[0])
        )

    # ---------- PANEL ADMIN (PRECIOS, ENVÍOS, REPORTES Y AUDITORÍA) ----------
    def abrir_panel_admin(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Panel de Administración - TechStore")
        ventana.geometry("820x520")
        ventana.grab_set()

        tabs = ctk.CTkTabview(ventana)
        tabs.pack(fill="both", expand=True, padx=15, pady=15)
        tab_ventas = tabs.add("Top Ventas")
        tab_aud = tabs.add("Auditoría Precios")
        tab_precio = tabs.add("Cambiar Precio")
        tab_envio = tabs.add("Asignar Envío")

        # 1. Top Ventas (GROUP BY + SUM)
        self._crear_tabla(
            tab_ventas,
            ("Producto", "Unidades Vendidas", "Ingresos ($)"),
            Reporte.productos_mas_vendidos()
        )

        # 2. Auditoría de Precios (alimentada por trigger_auditoria_precio)
        self._crear_tabla(
            tab_aud,
            ("ID", "Producto", "Precio Ant.", "Precio Nuevo", "Usuario DB", "Fecha"),
            Reporte.auditoria_precios()
        )

        # 3. Cambiar Precio (dispara el trigger)
        ctk.CTkLabel(tab_precio, text="Actualizar precio de un producto (activa el Trigger de Auditoría)").pack(pady=(20, 10))
        e_id_prod = ctk.CTkEntry(tab_precio, placeholder_text="ID del Producto (ej. PROD-001)", width=280)
        e_id_prod.pack(pady=8)
        e_nuevo_p = ctk.CTkEntry(tab_precio, placeholder_text="Nuevo Precio (ej. 199.99)", width=280)
        e_nuevo_p.pack(pady=8)

        def guardar_precio():
            try:
                Producto.actualizar_precio(e_id_prod.get().strip(), float(e_nuevo_p.get().strip()))
                messagebox.showinfo("Actualizado", "Precio actualizado y registrado en auditoria_precios.")
                self.buscar_productos()
                ventana.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(tab_precio, text="Guardar Nuevo Precio", fg_color="#ff6600", command=guardar_precio).pack(pady=15)

        # 4. Asignar Envío (CALL asignar_envio)
        ctk.CTkLabel(tab_envio, text="Asignar envío a un cliente (CALL asignar_envio)").pack(pady=(20, 10))
        e_ci_cli = ctk.CTkEntry(tab_envio, placeholder_text="CI del Cliente", width=280)
        e_ci_cli.pack(pady=6)
        e_ci_ag = ctk.CTkEntry(tab_envio, placeholder_text="CI del Agente", width=280)
        e_ci_ag.pack(pady=6)
        e_track = ctk.CTkEntry(tab_envio, placeholder_text="Código de seguimiento (ej. TRACK-2026)", width=280)
        e_track.pack(pady=6)

        def crear_envio():
            try:
                Envio.asignar(e_ci_cli.get().strip(), e_ci_ag.get().strip(), e_track.get().strip())
                messagebox.showinfo("Envío Asignado", "El envío se registró correctamente en PostgreSQL.")
                ventana.destroy()
            except Exception as e:
                messagebox.showerror("Error al asignar envío", str(e))

        ctk.CTkButton(tab_envio, text="Registrar Envío", fg_color="#ff6600", command=crear_envio).pack(pady=15)

    def _crear_tabla(self, parent, columnas, filas):
        tabla = ttk.Treeview(parent, columns=columnas, show="headings")
        for col in columnas:
            tabla.heading(col, text=col)
            tabla.column(col, anchor="center", width=130)
        tabla.pack(fill="both", expand=True, padx=10, pady=10)
        for f in filas:
            tabla.insert("", "end", values=f)


if __name__ == "__main__":
    try:
        DatabaseConnector.initialize_pool()
        app = EcommerceApp()
        app.mainloop()
    except Exception as ex:
        print(f"Error crítico al iniciar la aplicación: {ex}")
    finally:
        DatabaseConnector.close_pool()