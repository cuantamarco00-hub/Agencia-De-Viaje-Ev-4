from dominio.validation import validate_id, validate_int

STATUSES = ("pending", "confirmed", "cancelled")


class Reservation:
    """A client's booking of one departure for one or more passengers."""

    def __init__(self, user_id, departure_id, passengers, total_price, status="confirmed",
                 id=None, reservation_date=None):
        self.id = id
        self.user_id = validate_id(user_id, "El usuario")
        self.departure_id = validate_id(departure_id, "La salida")
        if not passengers:
            raise ValueError("La reserva debe tener al menos un pasajero.")
        documents = [p.document for p in passengers]
        if len(set(documents)) != len(documents):
            raise ValueError("No puede repetir el documento de un pasajero en la misma reserva.")
        self.passengers = list(passengers)
        self.total_price = validate_int(total_price, "El precio total", 0)
        if status not in STATUSES:
            raise ValueError(f"El estado debe ser uno de: {', '.join(STATUSES)}.")
        self.status = status
        self.reservation_date = None if reservation_date is None else str(reservation_date)
