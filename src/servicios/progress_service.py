from dominio.progress import ProgressEntry
from dominio.validation import validate_date, validate_id
from persistencia.connection import transaction
from persistencia.progress_dao import ProgressDAO
from servicios.permissions import require_admin


def register_progress(session, passenger_id, stage_id, status):
    """The administrator marks a passenger's stage as pending / in_progress / completed."""
    require_admin(session)
    passenger_id = validate_id(passenger_id, "El pasajero")
    stage_id = validate_id(stage_id, "La etapa")
    entry = ProgressEntry(passenger_id, stage_id, status, session["user_id"])
    context = ProgressDAO.passenger_context(passenger_id)
    if context is None:
        raise ValueError("No existe un pasajero con ese ID.")
    _, reservation_status, package_id = context
    if reservation_status == "cancelled":
        raise ValueError("La reserva del pasajero está cancelada.")
    if not ProgressDAO.stage_belongs_to_package(stage_id, package_id):
        raise ValueError("Esa etapa no pertenece al paquete del pasajero.")
    with transaction() as conn:
        current = ProgressDAO.stage_in_progress(passenger_id, conn)
        if status == "in_progress" and current not in (None, stage_id):
            raise ValueError("El pasajero ya está cursando otra etapa; complétela antes de iniciar una nueva.")
        ProgressDAO.upsert(entry, conn)


def passenger_state(total_stages, completed, in_progress):
    """pending / traveling / finished, from the stage counters."""
    if total_stages > 0 and completed == total_stages:
        return "finished"
    if completed > 0 or in_progress > 0:
        return "traveling"
    return "pending"


def passenger_report(session, package_id=None, date_from=None, date_to=None, state=None):
    """Passengers by package, period (departure start date) and state."""
    require_admin(session)
    package_id = None if package_id in (None, "") else validate_id(package_id, "El paquete")
    date_from = None if date_from in (None, "") else validate_date(date_from, "La fecha desde").isoformat()
    date_to = None if date_to in (None, "") else validate_date(date_to, "La fecha hasta").isoformat()
    if date_from and date_to and date_to < date_from:
        raise ValueError("La fecha 'hasta' no puede ser anterior a 'desde'.")
    if state not in (None, "", "pending", "traveling", "finished"):
        raise ValueError("El estado debe ser pending, traveling o finished.")
    rows = ProgressDAO.passenger_report(package_id, date_from, date_to)
    for row in rows:
        row["state"] = passenger_state(row["total_stages"], row["completed"], row["in_progress"])
    return [row for row in rows if not state or row["state"] == state]
