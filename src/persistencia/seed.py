import os
from datetime import date, timedelta

from dominio.departure import Departure
from dominio.destination import Destination
from dominio.package import Package
from persistencia.connection import DataIntegrityError
from persistencia.departure_dao import DepartureDAO
from persistencia.destination_dao import DestinationDAO
from persistencia.package_dao import PackageDAO
from persistencia.database_create import create_tables
from servicios import authentication_service 

SAMPLE_DESTINATIONS = [
    ("Santiago", "Santiago", "Chile", "Capital de Chile, entre cordillera y ciudad.", 120000),
    ("Buenos Aires", "Buenos Aires", "Argentina", "Ciudad de tango, cultura y gastronomía.", 150000),
    ("Mendoza", "Mendoza", "Argentina", "Región de viñedos al pie de los Andes.", 130000),
]


def seed_admin():
    password = os.getenv("ADMIN_PASSWORD", "")
    if not password:
        print("ADMIN_PASSWORD no está definido en .env: no se creó el administrador.")
        return
    created = authentication_service.create_admin(
        os.getenv("ADMIN_NAME", "Administrador"), os.getenv("ADMIN_EMAIL", "admin@viajesaventura.cl"), password)
    print("Administrador creado." if created else "El administrador ya existía.")


def seed_catalog():
    if DestinationDAO.list_all():
        print("Ya hay destinos; no se insertó el catálogo de ejemplo.")
        return
    destinations = []
    for name, city, country, description, cost in SAMPLE_DESTINATIONS:
        destination = Destination(name, city, country, cost, description)
        DestinationDAO.create(destination)
        destinations.append(destination)
    package = Package("Cuyo y Río de la Plata", "Santiago, Mendoza y Buenos Aires en un solo viaje.")
    for destination in (destinations[0], destinations[2], destinations[1]):
        package.add_stop(destination)
    package.validate_itinerary()
    PackageDAO.create(package)
    start = date.today() + timedelta(days=30)
    # 3 seats, like the "una salida con tres cupos" challenge
    DepartureDAO.create(Departure(package.id, start.isoformat(), (start + timedelta(days=7)).isoformat(),
                                  package.total_cost(), 3))
    print("Destinos, paquete y salida de ejemplo insertados.")


if __name__ == "__main__":
    try:
        create_tables()
        seed_admin()
        seed_catalog()
    except (ConnectionError, DataIntegrityError) as error:
        print(error)
