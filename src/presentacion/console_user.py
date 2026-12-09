import sqlite3

import pymysql

from persistencia.connection import DataIntegrityError

STATUS_ES = {
    "pending": "Pendiente", "in_progress": "En curso", "completed": "Completada",
    "confirmed": "Confirmada", "cancelled": "Cancelada",
    "traveling": "Viajando", "finished": "Finalizado",
}


def ask(prompt):
    return input(prompt).strip()


def ask_optional(prompt):
    """Empty answer means 'no change' / 'no filter'."""
    return ask(prompt + " (Enter para omitir): ")


def money(value):
    return "$" + f"{int(value):,}".replace(",", ".")


def title(text):
    print("\n" + "=" * 60)
    print(text)
    print("=" * 60)


def show_table(headers, rows):
    if not rows:
        print("(sin resultados)")
        return
    table = [[str(cell) for cell in row] for row in rows]
    widths = [max(len(str(h)), *(len(r[i]) for r in table)) for i, h in enumerate(headers)]
    print("  ".join(str(h).ljust(widths[i]) for i, h in enumerate(headers)))
    print("  ".join("-" * w for w in widths))
    for row in table:
        print("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)))


def run(action, *args):
    """Run one menu action: any error becomes a Spanish message and the menu continues."""
    try:
        return action(*args)
    except (ValueError, PermissionError, ConnectionError, DataIntegrityError) as error:
        print(f"\n[!] {error}")
    except (sqlite3.Error, pymysql.MySQLError):
        print("\n[!] Ocurrió un error con la base de datos. Intente nuevamente.")
    except (KeyboardInterrupt, EOFError):
        print("\n[!] Operación cancelada.")
    return None


def choose_menu(heading, options):
    """options = [(key, label, function)]. Returns False when the user leaves the menu."""
    title(heading)
    for key, label, _ in options:
        print(f"  {key}) {label}")
    answer = ask("Elija una opción: ")
    for key, _, function in options:
        if answer == key:
            if function is None:
                return False
            run(function)
            return True
    print("\n[!] Opción no válida.")
    return True
