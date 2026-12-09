from dominio.validation import validate_int
from presentacion.user_menu import show_detail, show_offers
from presentacion.console_user import STATUS_ES, ask, ask_optional, choose_menu, money, show_table, title
from servicios import (destination_service, package_service, progress_service, reservation_service)


# ---------- destinations
def list_destinations(session):
    title("Destinos")
    rows = destination_service.list_destinations(session)
    show_table(["ID", "Nombre", "Ciudad", "País", "Costo base", "Estado"],
               [(d.id, d.name, d.city, d.country, money(d.base_cost), "Activo" if d.active else "Retirado")
                for d in rows])


def create_destination(session):
    destination_id = destination_service.create_destination(
        session, ask("Nombre: "), ask("Ciudad: "), ask("País: "), ask("Costo base (entero): "),
        ask("Descripción (opcional): "))
    print(f"\nDestino #{destination_id} registrado.")


def update_destination(session):
    list_destinations(session)
    destination_id = ask("\nID del destino a modificar: ")
    print("Deje vacío lo que no quiere cambiar.")
    destination_service.update_destination(
        session, destination_id,
        name=ask_optional("Nombre") or None, city=ask_optional("Ciudad") or None,
        country=ask_optional("País") or None, base_cost=ask_optional("Costo base") or None,
        description=ask_optional("Descripción") or None)
    print("\nDestino actualizado.")


def retire_destination(session):
    list_destinations(session)
    destination_service.retire_destination(session, ask("\nID del destino a retirar: "))
    print("\nDestino retirado: ya no se ofrece, pero los viajes anteriores lo conservan.")


def reactivate_destination(session):
    list_destinations(session)
    destination_service.reactivate_destination(session, ask("\nID del destino a reactivar: "))
    print("\nDestino reactivado.")


def delete_destination(session):
    list_destinations(session)
    destination_id = ask("\nID del destino a eliminar: ")
    if ask("Esta acción es definitiva. Escriba SI para confirmar: ").upper() != "SI":
        print("\nNo se eliminó nada.")
        return
    destination_service.delete_destination(session, destination_id)
    print("\nDestino eliminado.")


def destinations_menu(session):
    options = [
        ("1", "Listar destinos", lambda: list_destinations(session)),
        ("2", "Registrar destino", lambda: create_destination(session)),
        ("3", "Modificar destino", lambda: update_destination(session)),
        ("4", "Retirar destino (conserva el historial)", lambda: retire_destination(session)),
        ("5", "Reactivar destino", lambda: reactivate_destination(session)),
        ("6", "Eliminar destino (solo si no está en paquetes)", lambda: delete_destination(session)),
        ("0", "Volver", None),
    ]
    while choose_menu("Gestión de destinos", options):
        pass


# ---------- packages
def list_packages(session):
    title("Paquetes")
    rows = package_service.list_packages(session)
    show_table(["ID", "Paquete", "Itinerario (en orden)", "Costo calculado"],
               [(p.id, p.name, " > ".join(s.name for s in p.get_itinerary()), money(p.total_cost())) for p in rows])


def create_package(session):
    list_destinations(session)
    ids = ask("\nIDs de los destinos en orden de visita, separados por coma (mínimo 2): ")
    destination_ids = [part.strip() for part in ids.split(",") if part.strip()]
    package_id = package_service.create_package(session, ask("Nombre del paquete: "),
                                                ask("Descripción (opcional): "), destination_ids)
    print(f"\nPaquete #{package_id} creado. Costo calculado: "
          f"{money(package_service.suggested_price(session, package_id))}")


def add_departure(session):
    list_packages(session)
    package_id = ask("\nID del paquete: ")
    suggested = money(package_service.suggested_price(session, package_id))
    departure_id = package_service.add_departure(
        session, package_id, ask("Fecha de inicio (AAAA-MM-DD): "), ask("Fecha de término (AAAA-MM-DD): "),
        ask("Cupos: "), ask(f"Precio por persona (Enter usa el costo calculado {suggested}): "))
    print(f"\nSalida #{departure_id} creada.")


def list_departures(session):
    list_packages(session)
    rows = package_service.list_departures(session, ask("\nID del paquete: "))
    show_table(["Salida", "Inicio", "Término", "Precio", "Cupos totales", "Reservados", "Disponibles"],
               [(d.id, d.start_date, d.end_date, money(d.price), d.total_seats, d.reserved_seats,
                 d.available_seats) for d in rows])


def packages_menu(session):
    options = [
        ("1", "Listar paquetes", lambda: list_packages(session)),
        ("2", "Crear paquete", lambda: create_package(session)),
        ("3", "Agregar fecha de salida a un paquete", lambda: add_departure(session)),
        ("4", "Ver salidas y cupos de un paquete", lambda: list_departures(session)),
        ("0", "Volver", None),
    ]
    while choose_menu("Gestión de paquetes", options):
        pass


# ---------- reservations and progress
def list_reservations(session):
    title("Reservas")
    rows = reservation_service.history(session)
    show_table(["ID", "Cliente", "Paquete", "Inicio", "Total", "Estado"],
               [(r["id"], r["client"], r["package"], r["start_date"], money(r["total_price"]),
                 STATUS_ES[r["status"]]) for r in rows])


def reservation_detail(session):
    list_reservations(session)
    show_detail(reservation_service.detail(session, ask("\nID de la reserva: ")))


def register_progress(session):
    list_reservations(session)
    info = reservation_service.detail(session, ask("\nID de la reserva: "))
    show_detail(info)
    passenger_id = validate_int(ask("\nID del pasajero: "), "El ID del pasajero", 1)
    order = validate_int(ask("Número de etapa (columna Etapa): "), "La etapa", 1)
    stage = next((r for r in info["progress"] if r["passenger_id"] == passenger_id and r["order"] == order), None)
    if stage is None:
        raise ValueError("Ese pasajero o esa etapa no existe en la reserva.")
    status = ask("Estado (pending / in_progress / completed): ")
    progress_service.register_progress(session, passenger_id, stage["stage_id"], status)
    print("\nAvance registrado.")


def passenger_report(session):
    rows = progress_service.passenger_report(
        session, ask_optional("ID del paquete"), ask_optional("Salidas desde (AAAA-MM-DD)"),
        ask_optional("Salidas hasta (AAAA-MM-DD)"), ask_optional("Estado (pending / traveling / finished)"))
    title("Pasajeros")
    show_table(["ID", "Pasajero", "Documento", "Paquete", "Inicio", "Etapas", "Completadas", "En curso", "Estado"],
               [(r["passenger_id"], r["passenger"], r["document"], r["package"], r["start_date"],
                 r["total_stages"], r["completed"], r["in_progress"], STATUS_ES[r["state"]]) for r in rows])


def admin_menu(session):
    options = [
        ("1", "Destinos", lambda: destinations_menu(session)),
        ("2", "Paquetes y salidas", lambda: packages_menu(session)),
        ("3", "Ver reservas", lambda: list_reservations(session)),
        ("4", "Detalle de una reserva", lambda: reservation_detail(session)),
        ("5", "Registrar avance del viaje", lambda: register_progress(session)),
        ("6", "Pasajeros por paquete, período y estado", lambda: passenger_report(session)),
        ("0", "Cerrar sesión", None),
    ]
    while choose_menu(f"Menú del administrador - {session['name']}", options):
        pass
