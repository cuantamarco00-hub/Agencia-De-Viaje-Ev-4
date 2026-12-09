from dominio.validation import validate_date_range, validate_id, validate_int


class Departure:
    """One date of a package, with its own price and seats."""

    def __init__(self, package_id, start_date, end_date, price, total_seats, id=None, reserved_seats=0):
        self.id = id
        self.package_id = validate_id(package_id, "El paquete")
        start, end = validate_date_range(start_date, end_date)
        self.start_date = start.isoformat()
        self.end_date = end.isoformat()
        self.price = validate_int(price, "El precio", 0)
        self.total_seats = validate_int(total_seats, "Los cupos", 1)
        self.reserved_seats = validate_int(reserved_seats, "Los cupos reservados", 0)

    @property
    def available_seats(self):
        return self.total_seats - self.reserved_seats

    def has_room(self, passengers):
        return passengers <= self.available_seats
