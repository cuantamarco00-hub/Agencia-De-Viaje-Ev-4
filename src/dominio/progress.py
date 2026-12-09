from dominio.validation import validate_id

STATUSES = ("pending", "in_progress", "completed")


class ProgressEntry:
    """State of one passenger in one stage (a destination of the package)."""

    def __init__(self, passenger_id, stage_id, status, updated_by):
        self.passenger_id = validate_id(passenger_id, "El pasajero")
        self.stage_id = validate_id(stage_id, "La etapa")
        if status not in STATUSES:
            raise ValueError(f"El estado debe ser uno de: {', '.join(STATUSES)}.")
        self.status = status
        self.updated_by = validate_id(updated_by, "El responsable")
