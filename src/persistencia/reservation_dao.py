from dominio.passengers import Passenger
from persistencia.base_dao import BaseDAO, to_text

SUMMARY = (
    "SELECT r.id, r.user_id, u.name, r.departure_id, pk.id, pk.name, d.start_date, d.end_date, "
    "r.reservation_date, r.total_price, r.status "
    "FROM reservations r JOIN users u ON u.id = r.user_id "
    "JOIN package_departures d ON d.id = r.departure_id "
    "JOIN packages pk ON pk.id = d.package_id"
)


def _to_summary(row):
    return {
        "id": row[0], "user_id": row[1], "client": row[2], "departure_id": row[3],
        "package_id": row[4], "package": row[5], "start_date": to_text(row[6]), "end_date": to_text(row[7]),
        "reservation_date": to_text(row[8]), "total_price": row[9], "status": row[10],
    }


class ReservationDAO(BaseDAO):
    @staticmethod
    def create(reservation, conn):
        """Save reservation and passengers with the caller's transaction."""
        reservation_id, _ = ReservationDAO.write(
            "INSERT INTO reservations (user_id, departure_id, total_price, status) VALUES (?, ?, ?, ?)",
            (reservation.user_id, reservation.departure_id, reservation.total_price, reservation.status), conn)
        for passenger in reservation.passengers:
            ReservationDAO.write(
                "INSERT INTO passengers (reservation_id, full_name, document) VALUES (?, ?, ?)",
                (reservation_id, passenger.full_name, passenger.document), conn)
        reservation.id = reservation_id
        return reservation_id

    @staticmethod
    def get_summary(reservation_id):
        rows = ReservationDAO.read(SUMMARY + " WHERE r.id = ?", (reservation_id,))
        return _to_summary(rows[0]) if rows else None

    @staticmethod
    def list_summaries(user_id=None):
        sql = SUMMARY
        params = ()
        if user_id is not None:
            sql += " WHERE r.user_id = ?"
            params = (user_id,)
        rows = ReservationDAO.read(sql + " ORDER BY r.reservation_date DESC, r.id DESC", params)
        return [_to_summary(row) for row in rows]

    @staticmethod
    def passengers_of(reservation_id):
        rows = ReservationDAO.read(
            "SELECT id, full_name, document FROM passengers WHERE reservation_id = ? ORDER BY id",
            (reservation_id,))
        return [Passenger(row[1], row[2], id=row[0], reservation_id=reservation_id) for row in rows]

    @staticmethod
    def set_status(reservation_id, status):
        return ReservationDAO.write("UPDATE reservations SET status = ? WHERE id = ?", (status, reservation_id))[1]
