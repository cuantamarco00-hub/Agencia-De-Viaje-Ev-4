from dominio.destination import Destination
from dominio.user import ROLE_CLIENT
from dominio.validation import validate_id
from persistencia.connection import DataIntegrityError
from persistencia.destination_dao import DestinationDAO
from servicios.permissions import require_admin, require_session


def _get(destination_id):
    destination = DestinationDAO.get_by_id(validate_id(destination_id, "El destino"))
    if destination is None:
        raise ValueError("No existe un destino con ese ID.")
    return destination


def create_destination(session, name, city, country, base_cost, description=None):
    require_admin(session)
    destination = Destination(name, city, country, base_cost, description)
    try:
        return DestinationDAO.create(destination)
    except DataIntegrityError:
        raise ValueError("Ya existe un destino con ese nombre y país.")


def get_destination(session, destination_id):
    require_session(session)
    return _get(destination_id)


def list_destinations(session):
    """Clients only see destinations that are still offered."""
    require_session(session)
    return DestinationDAO.list_all(only_active=session["role"] == ROLE_CLIENT)


def update_destination(session, destination_id, name=None, city=None, country=None,
                       base_cost=None, description=None):
    """Only the fields that are not None change."""
    require_admin(session)
    destination = _get(destination_id)
    if name is not None:
        destination.name = name
    if city is not None:
        destination.city = city
    if country is not None:
        destination.country = country
    if base_cost is not None:
        destination.base_cost = base_cost
    if description is not None:
        destination.description = description
    try:
        DestinationDAO.update(destination)
    except DataIntegrityError:
        raise ValueError("Ya existe un destino con ese nombre y país.")
    return destination


def retire_destination(session, destination_id):
    """Stop offering a destination but keep it for past trips."""
    require_admin(session)
    destination = _get(destination_id)
    destination.retire()
    DestinationDAO.update(destination)


def reactivate_destination(session, destination_id):
    require_admin(session)
    destination = _get(destination_id)
    destination.reactivate()
    DestinationDAO.update(destination)


def delete_destination(session, destination_id):
    """Physical delete only when no package uses it (RF-03)."""
    require_admin(session)
    destination = _get(destination_id)
    if DestinationDAO.is_used_in_packages(destination.id):
        raise ValueError(f"No se puede eliminar {destination.name}: está asociado a paquetes. "
                         "Puede retirarlo para conservar el historial.")
    DestinationDAO.delete(destination.id)
