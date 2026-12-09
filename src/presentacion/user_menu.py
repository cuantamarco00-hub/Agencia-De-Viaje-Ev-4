from dominio.validation import validate_int
from servicios import package_service, reservation_service
from presentacion.console_user import STATUS_ES, ask, choose_menu, money, show_table, title


def show_offers(session):
    title("Oferta disponible")
    offers = package_service.list_offers(session)
    show_table(["Salida", "Paquete", "Itinerario", "Inicio", "Término", "Precio x persona", "Cupos"],
               [(d.id, p.name, " > ".join(s.name for s in p.get_itinerary()), d.start_date, d.end_date,
                 money(d.price), d.available_seats) for p, d in offers])


def book(session):
    show_offers(session)
    departure_id = ask("\nID de la salida a reservar: ")
    count = validate_int(ask("¿Cuántos pasajeros? "), "La cantidad de pasajeros", 1)
    passengers = []
    for number in range(1, count + 1):
        print(f"Pasajero {number}")
        passengers.append((ask("  Nombre completo: "), ask("  Documento (RUT/pasaporte): ")))
    reservation_id = reservation_service.book(session, departure_id, passengers)
    print(f"\nReserva #{reservation_id} confirmada.")


def my_reservations(session):
    title("Mis reservas")
    rows = reservation_service.history(session)
    show_table(["ID", "Paquete", "Inicio", "Término", "Reservada", "Total", "Estado"],
               [(r["id"], r["package"], r["start_date"], r["end_date"], r["reservation_date"],
                 money(r["total_price"]), STATUS_ES[r["status"]]) for r in rows])


def reservation_detail(session):
    my_reservations(session)
    reservation_id = ask("\nID de la reserva a consultar: ")
    show_detail(reservation_service.detail(session, reservation_id))


def show_detail(info):
    title(f"Reserva #{info['id']} - {info['package']} ({STATUS_ES[info['status']]})")
    print(f"Salida: {info['start_date']} a {info['end_date']}   Total: {money(info['total_price'])}")
    print("Itinerario: " + " > ".join(stop.name for stop in info["itinerary"]))
    print("\nPasajeros:")
    show_table(["ID", "Nombre", "Documento"], [(p.id, p.full_name, p.document) for p in info["passengers"]])
    print("\nAvance del viaje:")
    show_table(["Pasajero", "Etapa", "Destino", "Estado", "Actualizado", "Responsable"],
               [(r["passenger"], r["order"], r["destination"], STATUS_ES[r["status"]],
                 r["updated_at"] or "-", r["updated_by"] or "-") for r in info["progress"]])


def client_menu(session):
    options = [
        ("1", "Ver oferta de viajes", lambda: show_offers(session)),
        ("2", "Reservar un viaje", lambda: book(session)),
        ("3", "Mis reservas", lambda: my_reservations(session)),
        ("4", "Detalle y avance de una reserva", lambda: reservation_detail(session)),
        ("0", "Cerrar sesión", None),
    ]
    while choose_menu(f"Menú del cliente - {session['name']}", options):
        pass
