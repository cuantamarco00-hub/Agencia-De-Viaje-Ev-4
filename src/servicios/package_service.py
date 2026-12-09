from dominio.departure import Departure
from dominio.package import Package
from dominio.validation import validate_date, validate_id, validate_int
from persistencia.connection import DataIntegrityError, today
from persistencia.departure_dao import DepartureDAO
from persistencia.destination_dao import DestinationDAO
from persistencia.package_dao import PackageDAO
from servicios.permissions import require_admin, require_session


def create_package(session, name, description, destination_ids):
    """The order of destination_ids is the visit order."""
    require_admin(session)
    package = Package(name, description)
    for destination_id in destination_ids:
        destination = DestinationDAO.get_by_id(validate_id(destination_id, "El destino"))
        if destination is None:
            raise ValueError(f"No existe el destino con ID {destination_id}.")
        package.add_stop(destination)
    package.validate_itinerary()
    try:
        return PackageDAO.create(package)
    except DataIntegrityError:
        raise ValueError("Ya existe un paquete con ese nombre.")


def get_package(session, package_id):
    require_session(session)
    package = PackageDAO.get_by_id(validate_id(package_id, "El paquete"))
    if package is None:
        raise ValueError("No existe un paquete con ese ID.")
    return package


def list_packages(session):
    require_session(session)
    return PackageDAO.list_all()


def suggested_price(session, package_id):
    """Cost of the package = sum of its destinations' base costs (RF-06)."""
    return get_package(session, package_id).total_cost()


def add_departure(session, package_id, start_date, end_date, total_seats, price=None):
    """Create a date for a package. If price is empty, the calculated cost is used."""
    require_admin(session)
    package = get_package(session, package_id)
    if validate_date(start_date, "La fecha de inicio").isoformat() < today():
        raise ValueError("La fecha de inicio no puede ser anterior a hoy.")
    if price is None or str(price).strip() == "":
        price = package.total_cost()
    departure = Departure(package.id, start_date, end_date, price, validate_int(total_seats, "Los cupos", 1))
    return DepartureDAO.create(departure)


def list_departures(session, package_id):
    require_session(session)
    return DepartureDAO.list_by_package(validate_id(package_id, "El paquete"))


def list_offers(session):
    """Open offers: not started and with seats left (RF-07). [(Package, Departure)]"""
    require_session(session)
    offers = []
    names = {}
    for departure in DepartureDAO.list_open(today()):
        if departure.package_id not in names:
            names[departure.package_id] = PackageDAO.get_by_id(departure.package_id)
        offers.append((names[departure.package_id], departure))
    return offers
