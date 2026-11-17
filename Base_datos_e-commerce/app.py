import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from db_connector import DatabaseConnector
from modelos import Producto, Compra
import customtkinter as ctk


ctk.set_appearance_mode("System")  # Adopta el tema de tu computadora (Dark/Light)
ctk.set_default_color_theme("blue")

class EcommerceApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("TechStore - Catálogo Oficial")
        self.geometry("1100x700")
        
        # Configuración de la cuadrícula principal de la ventana
        self.grid_rowconfigure(2, weight=1) # Permite que el área de productos se expanda
        self.grid_columnconfigure(0, weight=1)
        
        # ================= 1. BARRA SUPERIOR (Header) =================
        self.frame_header = ctk.CTkFrame(self, height=65, corner_radius=0, fg_color="transparent")
        self.frame_header.grid(row=0, column=0, sticky="ew", padx=20, pady=15)
        self.frame_header.grid_columnconfigure(1, weight=1) # La barra de búsqueda toma el espacio sobrante
        
        # Logo / Marca comercial (Estilo AliExpress usa colores vibrantes)
        ctk.CTkLabel(self.frame_header, text="TechStore", font=ctk.CTkFont(size=26, weight="bold"), text_color="#ff6600").grid(row=0, column=0, padx=(0, 30))
        
        # Barra de Búsqueda
        self.entry_busqueda = ctk.CTkEntry(self.frame_header, placeholder_text="Buscar audífonos, celulares, micrófonos...", height=40)
        self.entry_busqueda.grid(row=0, column=1, sticky="ew", padx=10)
        
        self.btn_buscar = ctk.CTkButton(self.frame_header, text="🔍 Buscar", width=90, height=40, fg_color="#ff6600", hover_color="#cc5200")
        self.btn_buscar.grid(row=0, column=2, padx=10)
        
        # Botón de Login
        self.btn_login = ctk.CTkButton(self.frame_header, text="👤 Iniciar Sesión", width=120, height=40, fg_color="transparent", border_width=2, text_color=("black", "white"))
        self.btn_login.grid(row=0, column=3, padx=(10, 0))
        
        # ================= 2. PESTAÑAS DE CATEGORÍAS =================
        self.categorias = ["Todos", "Celulares", "Audífonos", "Micrófonos", "Parlantes"]
        self.tabs_categoria = ctk.CTkSegmentedButton(self, values=self.categorias, command=self.filtrar_categoria)
        self.tabs_categoria.grid(row=1, column=0, pady=(0, 15), padx=20)
        self.tabs_categoria.set("Todos") # Selección por defecto
        
        # ================= 3. ÁREA DE PRODUCTOS (Vitrina) =================
        self.frame_productos = ctk.CTkScrollableFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_productos.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # Configurar 4 columnas responsivas para las tarjetas de productos
        self.frame_productos.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Iniciar la carga visual
        self.cargar_productos_ui()
        
    def filtrar_categoria(self, categoria_seleccionada):
        """Se activa automáticamente al hacer clic en las pestañas superiores."""
        self.cargar_productos_ui(filtro=categoria_seleccionada)

    def cargar_productos_ui(self, filtro="Todos"):
        """Limpia la vitrina y renderiza los productos como tarjetas individuales."""
        # Limpiar la pantalla actual
        for widget in self.frame_productos.winfo_children():
            widget.destroy()
            
        # =========================================================
        # AQUÍ CONECTAS CON TU BD: productos = Producto.obtener_todos()
        # Para mantener el orden del ejemplo, usamos datos estructurados:
        # =========================================================
        productos_bd = [
            {"id": "CEL-01", "nombre": "Smartphone X Pro 128GB", "precio": 899.99, "categoria": "Celulares"},
            {"id": "AUD-02", "nombre": "Audífonos Inalámbricos Z Noise Cancelling", "precio": 59.99, "categoria": "Audífonos"},
            {"id": "MIC-01", "nombre": "Micrófono Condensador USB Podcast", "precio": 120.50, "categoria": "Micrófonos"},
            {"id": "PAR-05", "nombre": "Parlante Bluetooth Bass 360", "precio": 45.00, "categoria": "Parlantes"},
            {"id": "CEL-02", "nombre": "Smartphone Y Lite 64GB", "precio": 299.99, "categoria": "Celulares"},
        ]
        
        # Aplicar el filtro de la pestaña seleccionada
        if filtro != "Todos":
            productos_bd = [p for p in productos_bd if p["categoria"] == filtro]
        
        # Generar las tarjetas en formato de cuadrícula (4 por fila)
        fila, columna = 0, 0
        for prod in productos_bd:
            self.crear_tarjeta_producto(prod, fila, columna)
            columna += 1
            if columna > 3: 
                columna = 0
                fila += 1

    def crear_tarjeta_producto(self, producto, fila, columna):
        """Dibuja un contenedor visual estilo tarjeta de e-commerce."""
        tarjeta = ctk.CTkFrame(self.frame_productos, corner_radius=10, fg_color=("gray90", "gray15"))
        tarjeta.grid(row=fila, column=columna, padx=10, pady=10, sticky="nsew")
        
        # 1. Simulación de Imagen
        ctk.CTkLabel(tarjeta, text="📷\nImagen del\nProducto", width=160, height=140, fg_color=("gray80", "gray25"), corner_radius=10).pack(pady=(15, 10), padx=15)
        
        # 2. Nombre del producto (Wraplength fuerza el salto de línea si es muy largo)
        ctk.CTkLabel(tarjeta, text=producto["nombre"], font=ctk.CTkFont(size=14, weight="bold"), wraplength=150).pack(pady=(0, 5), padx=10)
        
        # 3. Precio destacado
        ctk.CTkLabel(tarjeta, text=f"${producto['precio']}", font=ctk.CTkFont(size=20, weight="bold"), text_color="#ff6600").pack(pady=(0, 15))
        
        # 4. Botón de Compra
        btn_comprar = ctk.CTkButton(tarjeta, text="Añadir al carrito", fg_color="#ff6600", hover_color="#cc5200", 
                                    command=lambda p=producto: self.procesar_compra(p))
        btn_comprar.pack(pady=(0, 15), padx=15)
        
    def procesar_compra(self, producto):
        """Se activa al hacer clic en 'Añadir al carrito'."""
        print(f"Iniciando transacción para: {producto['id']}")
        # Aquí llamas a tu método real: Compra.registrar(producto['id'], 'CI_CLIENTE', 1)

if __name__ == "__main__":
    # DatabaseConnector.initialize_pool()
    app = EcommerceApp()
    app.mainloop()