from dominio.destination import Destination
from persistencia.base_dao import BaseDAO

COLUMNS = "id, name, city, country, description, base_cost, active"


def _to_destination(row):
    return Destination(row[1], row[2], row[3], row[5], row[4], bool(row[6]), id=row[0])


class DestinationDAO(BaseDAO):
    @staticmethod
    def create(destination):
        sql = ("INSERT INTO destinations (name, city, country, description, base_cost, active) "
               "VALUES (?, ?, ?, ?, ?, ?)")
        params = (destination.name, destination.city, destination.country, destination.description,
                  destination.base_cost, 1 if destination.active else 0)
        last_id, _ = DestinationDAO.write(sql, params)
        destination.id = last_id
        return last_id

    @staticmethod
    def get_by_id(destination_id, conn=None):
        rows = DestinationDAO.read(f"SELECT {COLUMNS} FROM destinations WHERE id = ?", (destination_id,), conn)
        return _to_destination(rows[0]) if rows else None

    @staticmethod
    def update(destination):
        sql = ("UPDATE destinations SET name = ?, city = ?, country = ?, description = ?, "
               "base_cost = ?, active = ? WHERE id = ?")
        params = (destination.name, destination.city, destination.country, destination.description,
                  destination.base_cost, 1 if destination.active else 0, destination.id)
        return DestinationDAO.write(sql, params)[1]

    @staticmethod
    def delete(destination_id):
        return DestinationDAO.write("DELETE FROM destinations WHERE id = ?", (destination_id,))[1]

    @staticmethod
    def list_all(only_active=False):
        sql = f"SELECT {COLUMNS} FROM destinations"
        if only_active:
            sql += " WHERE active = 1"
        rows = DestinationDAO.read(sql + " ORDER BY name")
        return [_to_destination(row) for row in rows]

    @staticmethod
    def is_used_in_packages(destination_id):
        rows = DestinationDAO.read(
            "SELECT COUNT(*) FROM package_destinations WHERE destination_id = ?", (destination_id,))
        return rows[0][0] > 0
