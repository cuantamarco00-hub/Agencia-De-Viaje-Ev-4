import datetime
from dominio.validaciones import validar_id, validar_fecha, validar_texto

class registro_avances:
    def __init__(self, id, fecha, descripcion, estado):
        self.id = validar_id(id)
        self.fecha = validar_fecha(fecha)
        self.descripcion = validar_texto(descripcion)
        self.estado = validar_texto(estado)
        self.descripcion = descripcion
        self.estado = estado