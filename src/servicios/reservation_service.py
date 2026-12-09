from dominio.passengers import Passenger
from dominio.reservation import Reservation
from dominio.validation import validate_id
from persistencia.connection import DataIntegrityError, today, transaction
from persistencia.departure_dao import DepartureDAO
from persistencia.package_dao import PackageDAO
from persistencia.progress_dao import ProgressDAO
from persistencia.reservation_dao import ReservationDAO
from servicios.permissions import require_client, require_owner_or_admin, require_session


def book(session, departure_id, passengers):
    """A client books a departure. passengers = [(full_name, document), ...].

    Seats are checked and the reservation saved in ONE transaction, so two
    requests cannot take the same seats.
    """
    require_client(session)
    departure_id = validate_id(departure_id, "La salida")
    people = [Passenger(name, document) for name, document in passengers]
    if not people:
        raise ValueError("Debe indicar al menos un pasajero.")
    try:
        with transaction() as conn:
            DepartureDAO.lock(departure_id, conn)
            departure = DepartureDAO.get_by_id(departure_id, conn)
            if departure is None:
                raise ValueError("No existe esa salida.")
            if departure.start_date < today():
                raise ValueError("Esa salida ya comenzó y no admite reservas.")
            if not departure.has_room(len(people)):
                raise ValueError(f"No hay cupos suficientes: quedan {departure.available_seats} "
                                 f"y solicitó {len(people)}.")
            reservation = Reservation(session["user_id"], departure.id, people,
                                      departure.price * len(people), "confirmed")
            return ReservationDAO.create(reservation, conn)
    except DataIntegrityError:
        raise ValueError("No se pudo guardar la reserva: revise los datos de los pasajeros.")


def history(session):
    """A client gets only its own reservations; the administrator gets all."""
    require_session(session)
    user_id = session["user_id"] if session["role"] == "client" else None
    return ReservationDAO.list_summaries(user_id)


def detail(session, reservation_id):
    """Reservation + passengers + itinerary + progress (price and itinerary of the trip)."""
    summary = ReservationDAO.get_summary(validate_id(reservation_id, "La reserva"))
    if summary is None:
        raise ValueError("No existe una reserva con ese ID.")
    require_owner_or_admin(session, summary["user_id"])
    summary["passengers"] = ReservationDAO.passengers_of(summary["id"])
    summary["itinerary"] = [stop for _, stop in PackageDAO.stages_of(summary["package_id"])]
    summary["progress"] = ProgressDAO.list_for_reservation(summary["id"])
    return summary
