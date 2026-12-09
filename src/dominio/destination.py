from dominio.validation import validate_int, validate_optional_text, validate_text


class Destination:
    def __init__(self, name, city, country, base_cost, description=None, active=True, id=None):
        self.id = id
        self.name = name
        self.city = city
        self.country = country
        self.base_cost = base_cost
        self.description = description
        self._active = bool(active)

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = validate_text(value, "El nombre", 100, 2)

    @property
    def city(self):
        return self._city

    @city.setter
    def city(self, value):
        self._city = validate_text(value, "La ciudad", 100, 2)

    @property
    def country(self):
        return self._country

    @country.setter
    def country(self, value):
        self._country = validate_text(value, "El país", 100, 2)

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, value):
        self._description = validate_optional_text(value, "La descripción", 500)

    @property
    def base_cost(self):
        return self._base_cost

    @base_cost.setter
    def base_cost(self, value):
        self._base_cost = validate_int(value, "El costo base", 0)

    @property
    def active(self):
        return self._active

    def retire(self):
        """The destination is no longer offered, but old trips keep it."""
        self._active = False

    def reactivate(self):
        self._active = True
