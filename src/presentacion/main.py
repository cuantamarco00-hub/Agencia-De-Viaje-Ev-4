import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from persistencia.database_create import create_tables
from persistencia.seed import seed_admin
from presentacion.admin_menu import admin_menu
from presentacion.user_menu import client_menu
from presentacion.console_user import ask, choose_menu, title
from servicios import authentication_service


def register():
    authentication_service.register_client(ask("Nombre completo: "), ask("Correo: "), ask("Contraseña (8+, letras y números): "))
    print("\nRegistro exitoso. Ya puede iniciar sesión.")


def login():
    session = authentication_service.login(ask("Correo: "), ask("Contraseña: "))
    print(f"\nBienvenido/a, {session['name']}.")
    (admin_menu if session["role"] == "admin" else client_menu)(session)


def main():
    title("VIAJES AVENTURA")
    options = [("1", "Registrarse como cliente", register), ("2", "Iniciar sesión", login), ("0", "Salir", None)]
    while choose_menu("Menú principal", options):
        pass
    print("\nHasta pronto.")


if __name__ == "__main__":
    try:
        create_tables()
        seed_admin()  # Crea el admin si falta (no lo repite ni lo reinicia).
    except ConnectionError as error:
        print(f"✗ {error}")
        print("  Revisa que MySQL (XAMPP) esté encendido y que los datos del archivo .env sean correctos.")
    else:
        try:
            main()
        except (KeyboardInterrupt, EOFError):
            print("\nPrograma cerrado.")