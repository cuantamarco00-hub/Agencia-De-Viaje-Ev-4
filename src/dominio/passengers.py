from dominio.validation import validate_document, validate_text


class Passenger:
    def __init__(self, full_name, document, id=None, reservation_id=None):
        self.id = id
        self.reservation_id = reservation_id
        self.full_name = full_name
        self.document = document

    @property
    def full_name(self):
        return self._full_name

    @full_name.setter
    def full_name(self, value):
        self._full_name = validate_text(value, "El nombre del pasajero", 150, 2)

    @property
    def document(self):
        return self._document

    @document.setter
    def document(self, value):
        self._document = validate_document(value)
