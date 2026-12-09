from persistencia.base_dao import BaseDAO, to_text


class ProgressDAO(BaseDAO):
    @staticmethod
    def passenger_context(passenger_id):
        """(reservation_id, reservation_status, package_id) of a passenger, or None."""
        rows = ProgressDAO.read(
            "SELECT r.id, r.status, d.package_id FROM passengers pa "
            "JOIN reservations r ON r.id = pa.reservation_id "
            "JOIN package_departures d ON d.id = r.departure_id WHERE pa.id = ?", (passenger_id,))
        return rows[0] if rows else None

    @staticmethod
    def stage_belongs_to_package(stage_id, package_id):
        rows = ProgressDAO.read(
            "SELECT COUNT(*) FROM package_destinations WHERE id = ? AND package_id = ?", (stage_id, package_id))
        return rows[0][0] > 0

    @staticmethod
    def stage_in_progress(passenger_id, conn=None):
        """stage_id currently in progress for the passenger, or None."""
        rows = ProgressDAO.read(
            "SELECT stage_id FROM passenger_progress WHERE passenger_id = ? AND status = 'in_progress'",
            (passenger_id,), conn)
        return rows[0][0] if rows else None

    @staticmethod
    def upsert(entry, conn):
        """One row per passenger and stage; it keeps the last date and responsible."""
        rows = ProgressDAO.read(
            "SELECT id FROM passenger_progress WHERE passenger_id = ? AND stage_id = ?",
            (entry.passenger_id, entry.stage_id), conn)
        if rows:
            ProgressDAO.write(
                "UPDATE passenger_progress SET status = ?, updated_by = ?, updated_at = CURRENT_TIMESTAMP "
                "WHERE id = ?", (entry.status, entry.updated_by, rows[0][0]), conn)
        else:
            ProgressDAO.write(
                "INSERT INTO passenger_progress (passenger_id, stage_id, status, updated_by) VALUES (?, ?, ?, ?)",
                (entry.passenger_id, entry.stage_id, entry.status, entry.updated_by), conn)

    @staticmethod
    def list_for_reservation(reservation_id):
        """Every passenger x stage with its state (pending when nothing was registered)."""
        rows = ProgressDAO.read(
            "SELECT pa.id, pa.full_name, pd.id, pd.visit_order, de.name, COALESCE(pp.status, 'pending'), "
            "pp.updated_at, u.name "
            "FROM passengers pa "
            "JOIN reservations r ON r.id = pa.reservation_id "
            "JOIN package_departures d ON d.id = r.departure_id "
            "JOIN package_destinations pd ON pd.package_id = d.package_id "
            "JOIN destinations de ON de.id = pd.destination_id "
            "LEFT JOIN passenger_progress pp ON pp.passenger_id = pa.id AND pp.stage_id = pd.id "
            "LEFT JOIN users u ON u.id = pp.updated_by "
            "WHERE r.id = ? ORDER BY pa.id, pd.visit_order", (reservation_id,))
        return [{"passenger_id": r[0], "passenger": r[1], "stage_id": r[2], "order": r[3], "destination": r[4],
                 "status": r[5], "updated_at": to_text(r[6]), "updated_by": r[7]} for r in rows]

    @staticmethod
    def passenger_report(package_id=None, date_from=None, date_to=None):
        """Passengers of non-cancelled reservations with their stage counters."""
        sql = (
            "SELECT pa.id, pa.full_name, pa.document, pk.name, d.start_date, d.end_date, "
            "(SELECT COUNT(*) FROM package_destinations x WHERE x.package_id = pk.id), "
            "(SELECT COUNT(*) FROM passenger_progress p WHERE p.passenger_id = pa.id AND p.status = 'completed'), "
            "(SELECT COUNT(*) FROM passenger_progress p WHERE p.passenger_id = pa.id AND p.status = 'in_progress') "
            "FROM passengers pa "
            "JOIN reservations r ON r.id = pa.reservation_id AND r.status <> 'cancelled' "
            "JOIN package_departures d ON d.id = r.departure_id "
            "JOIN packages pk ON pk.id = d.package_id WHERE 1 = 1"
        )
        params = []
        if package_id is not None:
            sql += " AND pk.id = ?"
            params.append(package_id)
        if date_from is not None:
            sql += " AND d.start_date >= ?"
            params.append(date_from)
        if date_to is not None:
            sql += " AND d.start_date <= ?"
            params.append(date_to)
        rows = ProgressDAO.read(sql + " ORDER BY d.start_date, pa.id", tuple(params))
        return [{"passenger_id": r[0], "passenger": r[1], "document": r[2], "package": r[3],
                 "start_date": to_text(r[4]), "end_date": to_text(r[5]),
                 "total_stages": r[6], "completed": r[7], "in_progress": r[8]} for r in rows]
