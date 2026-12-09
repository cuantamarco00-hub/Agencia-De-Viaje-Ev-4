import os
import sys

# Allows running with `python src/presentacion/main.py` from the project root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from persistencia.database_create import create_tables  # noqa: E402
from presentacion.admin_menu import admin_menu  # noqa: E402
from presentacion.user_menu import client_menu  # noqa: E402
from presentacion.console_user import ask, choose_menu, title  # noqa: E402
from servicios import auth_service  # noqa: E402


def register():
    auth_service.register_client(ask("Nombre completo: "), ask("Correo: "), ask("Contraseña (8+, letras y números): "))
    print("\nRegistro exitoso. Ya puede iniciar sesión.")


def login():
    session = auth_service.login(ask("Correo: "), ask("Contraseña: "))
    print(f"\nBienvenido/a, {session['name']}.")
    (admin_menu if session["role"] == "admin" else client_menu)(session)


def main():
    title("VIAJES AVENTURA")
    try:
        create_tables()
    except ConnectionError as error:
        print(f"\n[!] {error}\nRevise su archivo .env (vea .env.example).")
        return
    options = [("1", "Registrarse como cliente", register), ("2", "Iniciar sesión", login), ("0", "Salir", None)]
    while choose_menu("Menú principal", options):
        pass
    print("\nHasta pronto.")


if __name__ == "__main__":
    main()
