"""Punto de entrada de la aplicación de escritorio."""

from controllers.app_controller import AppController
from views.main_view import MainView


def main() -> None:
    """Inicia la aplicacion creando el controlador y mostrando la ventana principal."""
    MainView(AppController()).run()


if __name__ == "__main__":
    main()

