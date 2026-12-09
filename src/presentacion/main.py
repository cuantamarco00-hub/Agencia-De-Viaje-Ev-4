import os
import sys

from persistencia.database_create import create_tables
from presentacion.admin_menu import admin_menu 
from presentacion.user_menu import client_menu  
from presentacion.console_user import ask, choose_menu, title  
from servicios import authentication_service

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def register():
    authentication_service.register_client(ask("Nombre completo: "), ask("Correo: "), ask("Contraseña (8+, letras y números): "))
    print("\nRegistro exitoso. Ya puede iniciar sesión.")


def login():
    session = authentication_service.login(ask("Correo: "), ask("Contraseña: "))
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
