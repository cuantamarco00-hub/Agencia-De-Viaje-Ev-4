from dominio.validation import validate_optional_text, validate_text


class Package:
    MIN_STOPS = 2

    def __init__(self, name, description=None, id=None):
        self.id = id
        self.name = name
        self.description = description
        self._itinerary = []

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = validate_text(value, "El nombre del paquete", 100, 2)

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, value):
        self._description = validate_optional_text(value, "La descripción", 500)

    def add_stop(self, destination):
        """Add a destination at the end of the visit order."""
        if not destination.active:
            raise ValueError(f"El destino {destination.name} está retirado y no se puede usar en paquetes nuevos.")
        if any(stop.id == destination.id for stop in self._itinerary):
            raise ValueError(f"El destino {destination.name} ya está en el itinerario.")
        self._itinerary.append(destination)

    def set_itinerary(self, destinations):
        """Load an existing itinerary (e.g. from the database) without business checks."""
        self._itinerary = list(destinations)

    def get_itinerary(self):
        return list(self._itinerary)

    def validate_itinerary(self):
        if len(self._itinerary) < self.MIN_STOPS:
            raise ValueError(f"Un paquete debe combinar al menos {self.MIN_STOPS} destinos.")

    def total_cost(self):
        """Sum of the base costs of its destinations (RF-06)."""
        return sum(stop.base_cost for stop in self._itinerary)
