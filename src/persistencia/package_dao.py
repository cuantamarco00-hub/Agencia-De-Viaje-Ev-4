from dominio.package import Package
from persistencia.base_dao import BaseDAO
from persistencia.destination_dao import DestinationDAO, _to_destination


class PackageDAO(BaseDAO):
    @staticmethod
    def create(package):
        """Save the package and its itinerary in one transaction."""
        from persistencia.connection import transaction
        with transaction() as conn:
            package_id, _ = PackageDAO.write(
                "INSERT INTO packages (name, description) VALUES (?, ?)",
                (package.name, package.description), conn)
            for order, stop in enumerate(package.get_itinerary(), start=1):
                PackageDAO.write(
                    "INSERT INTO package_destinations (package_id, destination_id, visit_order) "
                    "VALUES (?, ?, ?)", (package_id, stop.id, order), conn)
        package.id = package_id
        return package_id

    @staticmethod
    def get_by_id(package_id, conn=None):
        rows = PackageDAO.read("SELECT id, name, description FROM packages WHERE id = ?", (package_id,), conn)
        if not rows:
            return None
        package = Package(rows[0][1], rows[0][2], id=rows[0][0])
        package.set_itinerary([stop for _, stop in PackageDAO.stages_of(package_id, conn)])
        return package

    @staticmethod
    def stages_of(package_id, conn=None):
        """Return [(stage_id, Destination)] in visit order. stage_id is package_destinations.id."""
        rows = PackageDAO.read(
            "SELECT pd.id, d.id, d.name, d.city, d.country, d.description, d.base_cost, d.active "
            "FROM package_destinations pd JOIN destinations d ON d.id = pd.destination_id "
            "WHERE pd.package_id = ? ORDER BY pd.visit_order", (package_id,), conn)
        return [(row[0], _to_destination(row[1:])) for row in rows]

    @staticmethod
    def list_all():
        rows = PackageDAO.read("SELECT id FROM packages ORDER BY name")
        return [PackageDAO.get_by_id(row[0]) for row in rows]

    @staticmethod
    def get_by_name(name):
        rows = PackageDAO.read("SELECT id FROM packages WHERE name = ?", (name,))
        return PackageDAO.get_by_id(rows[0][0]) if rows else None
