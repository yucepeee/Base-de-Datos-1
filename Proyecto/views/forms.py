"""Implementación Python del proyecto de base de datos."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, Optional, Sequence


class FormDialog(tk.Toplevel):
    """Ventana modal que construye y recopila datos de un formulario dinámico.

    Los campos se definen mediante una lista de diccionarios y pueden mostrarse
    como entradas de texto, listas de selección múltiple o listas desplegables.
    """
    
    def __init__(
        self,
        parent: tk.Misc,
        title: str,
        fields: Sequence[dict[str, Any]],
        width: int = 500,
    ):
        """Inicializa la ventana, crea los controles y espera la respuesta del usuario."""
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.transient(parent)
        self.result: Optional[dict[str, Any]] = None
        self._fields = list(fields)
        self._widgets: dict[str, Any] = {}
        self._choice_maps: dict[str, dict[str, Any]] = {}
        self._multi_values: dict[str, list[Any]] = {}

        body = ttk.Frame(self, padding=18)
        body.pack(fill="both", expand=True)
        body.columnconfigure(1, weight=1)

        for row, field in enumerate(self._fields):
            ttk.Label(body, text=field["label"]).grid(
                row=row, column=0, sticky="w", padx=(0, 14), pady=6
            )
            key = field["key"]
            choices = field.get("choices")
            if field.get("multiple"):
                listbox = tk.Listbox(
                    body,
                    selectmode=tk.MULTIPLE,
                    height=min(max(len(choices or []), 3), 6),
                    exportselection=False,
                    width=42,
                )
                values = []
                for display, value in choices or []:
                    values.append(value)
                    listbox.insert(tk.END, display)
                listbox.grid(row=row, column=1, sticky="ew", pady=6)
                selected = set(field.get("value") or [])
                for index, value in enumerate(values):
                    if value in selected:
                        listbox.selection_set(index)
                self._widgets[key] = listbox
                self._multi_values[key] = values
            elif choices is not None:
                combo = ttk.Combobox(
                    body,
                    state="readonly",
                    width=42,
                    values=[display for display, _ in choices],
                )
                combo.grid(row=row, column=1, sticky="ew", pady=6)
                display_map = {display: value for display, value in choices}
                for display, value in choices:
                    if value == field.get("value"):
                        combo.set(display)
                        break
                self._widgets[key] = combo
                self._choice_maps[key] = display_map
            else:
                entry = ttk.Entry(body, width=45)
                entry.grid(row=row, column=1, sticky="ew", pady=6)
                value = field.get("value")
                if value is not None:
                    entry.insert(0, str(value))
                self._widgets[key] = entry

        actions = ttk.Frame(body)
        actions.grid(
            row=len(self._fields), column=0, columnspan=2, sticky="e", pady=(16, 0)
        )
        ttk.Button(actions, text="Cancelar", command=self.destroy).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(actions, text="Guardar", command=self._submit).pack(side="right")

        self.geometry(f"{width}x{min(160 + 52 * len(self._fields), 620)}")
        self.grab_set()
        self.bind("<Escape>", lambda _event: self.destroy())
        self.wait_visibility()
        self.focus_set()

    def _submit(self) -> None:
        """Valida los campos obligatorios y guarda los valores antes de cerrar."""
        values: dict[str, Any] = {}
        for field in self._fields:
            key = field["key"]
            widget = self._widgets[key]
            if field.get("multiple"):
                value: Any = [
                    self._multi_values[key][index]
                    for index in widget.curselection()
                ]
            elif key in self._choice_maps:
                value = self._choice_maps[key].get(widget.get())
            else:
                value = widget.get().strip()

            if field.get("required") and (
                value is None or value == "" or value == []
            ):
                messagebox.showwarning(
                    "Dato requerido",
                    f"Completa el campo: {field['label']}.",
                    parent=self,
                )
                return
            values[key] = value

        self.result = values
        self.destroy()


def ask_form(
    parent: tk.Misc,
    title: str,
    fields: Sequence[dict[str, Any]],
    width: int = 500,
) -> Optional[dict[str, Any]]:
    """Abre un formulario modal y devuelve los datos ingresados o None si se cancela."""
    dialog = FormDialog(parent, title, fields, width=width)
    parent.wait_window(dialog)
    return dialog.result

