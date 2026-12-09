from dominio.departure import Departure
from persistencia.base_dao import BaseDAO, to_text
from persistencia.connection import lock_clause

# reserved = passengers of reservations that are not cancelled
SELECT = (
    "SELECT d.id, d.package_id, d.start_date, d.end_date, d.price, d.total_seats, "
    "(SELECT COUNT(*) FROM passengers pa JOIN reservations r ON r.id = pa.reservation_id "
    " WHERE r.departure_id = d.id AND r.status <> 'cancelled') "
    "FROM package_departures d"
)


def _to_departure(row):
    return Departure(row[1], to_text(row[2]), to_text(row[3]), row[4], row[5], id=row[0], reserved_seats=row[6])


class DepartureDAO(BaseDAO):
    @staticmethod
    def create(departure):
        sql = ("INSERT INTO package_departures (package_id, start_date, end_date, price, total_seats) "
               "VALUES (?, ?, ?, ?, ?)")
        params = (departure.package_id, departure.start_date, departure.end_date,
                  departure.price, departure.total_seats)
        last_id, _ = DepartureDAO.write(sql, params)
        departure.id = last_id
        return last_id

    @staticmethod
    def lock(departure_id, conn):
        """Lock the departure row so two bookings cannot take the same seats (MySQL)."""
        DepartureDAO.read("SELECT id FROM package_departures WHERE id = ?" + lock_clause(), (departure_id,), conn)

    @staticmethod
    def get_by_id(departure_id, conn=None):
        rows = DepartureDAO.read(SELECT + " WHERE d.id = ?", (departure_id,), conn)
        return _to_departure(rows[0]) if rows else None

    @staticmethod
    def list_by_package(package_id):
        rows = DepartureDAO.read(SELECT + " WHERE d.package_id = ? ORDER BY d.start_date", (package_id,))
        return [_to_departure(row) for row in rows]

    @staticmethod
    def list_open(today_text):
        """Departures that have not started and still have seats."""
        rows = DepartureDAO.read(
            SELECT + " JOIN packages pk ON pk.id = d.package_id WHERE d.start_date >= ? "
            "ORDER BY d.start_date", (today_text,))
        result = []
        for row in rows:
            departure = _to_departure(row)
            if departure.available_seats > 0:
                result.append(departure)
        return result
