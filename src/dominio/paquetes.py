class paquete:
    def __init__(self, id_paquete, nombre, descripcion, precio, fecha_inicio, fecha_fin):
        self.id_paquete = id_paquete
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not isinstance(valor, str):
            raise TypeError("El nombre debe ser una cadena de texto.")
        if len(valor) < 2:
            raise ValueError("El nombre debe tener al menos 2 caracteres.")
        self._nombre = valor

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor):
        if not isinstance(valor, str):
            raise TypeError("La descripción debe ser una cadena de texto.")
        if len(valor) < 5:
            raise ValueError("La descripción debe tener al menos 5 caracteres.")
        self._descripcion = valor

    @property
    def precio(self):
        return self._precio

    @precio.setter
    def precio(self, valor):
        if not isinstance(valor, (int, float)):
            raise TypeError("El precio debe ser un número.")
        if valor < 0:
            raise ValueError("El precio no puede ser negativo.")
        self._precio = valor

    @property
    def fecha_inicio(self):
        return self._fecha_inicio

    @fecha_inicio.setter
    def fecha_inicio(self, valor):
        if not isinstance(valor, str):
            raise TypeError("La fecha de inicio debe ser una cadena de texto.")
        # Aquí podrías agregar validaciones adicionales para el formato de la fecha
        self._fecha_inicio = valor

    @property
    def fecha_fin(self):
        return self._fecha_fin

    @fecha_fin.setter
    def fecha_fin(self, valor):
        if not isinstance(valor, str):
            raise TypeError("La fecha de fin debe ser una cadena de texto.")
        # Aquí podrías agregar validaciones adicionales para el formato de la fecha
        self._fecha_fin = valor