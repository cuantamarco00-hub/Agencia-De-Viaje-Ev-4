class pasajeros:
    def __init__(self, nombre, apellido, dni, fecha_nacimiento):
        self.nombre = nombre
        self.apellido = apellido
        self.dni = dni
        self.fecha_nacimiento = fecha_nacimiento
        self.paquete = None  # Inicializa el atributo paquete como None
        self.registro_avances = []  # Inicializa el atributo registro_avances como una lista vacía
        self.estado = "Activo"  # Inicializa el atributo estado como "Activo"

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
        def apellido(self):
            return self._apellido

        @apellido.setter
        def apellido(self, valor):
            if not isinstance(valor, str):
                raise TypeError("El apellido debe ser una cadena de texto.")
            if len(valor) < 2:
                raise ValueError("El apellido debe tener al menos 2 caracteres.")
            self._apellido = valor

        @property
        def dni(self):
            return self._dni

        @dni.setter
        def dni(self, valor):
            if not isinstance(valor, str):
                raise TypeError("El DNI debe ser una cadena de texto.")
            if len(valor) < 7 or len(valor) > 8:
                raise ValueError("El DNI debe tener entre 7 y 8 caracteres.")
            self._dni = valor

        @property
        def fecha_nacimiento(self):
            return self._fecha_nacimiento

        @fecha_nacimiento.setter
        def fecha_nacimiento(self, valor):
            if not isinstance(valor, str):
                raise TypeError("La fecha de nacimiento debe ser una cadena de texto.")
            # Aquí podrías agregar validaciones adicionales para el formato de la fecha
            self._fecha_nacimiento = valor

        @property
        def paquete(self):
            return self._paquete

        @paquete.setter
        def paquete(self, valor):
            self._paquete = valor

        @property
        def registro_avances(self):
            return self._registro_avances

        @registro_avances.setter
        def registro_avances(self, valor):
            if not isinstance(valor, list):
                raise TypeError("El registro de avances debe ser una lista.")
            self._registro_avances = valor

        @property
        def estado(self):
            return self._estado

        @estado.setter
        def estado(self, valor):
            if not isinstance(valor, str):
                raise TypeError("El estado debe ser una cadena de texto.")
            if valor not in ["Activo", "Inactivo"]:
                raise ValueError("El estado debe ser 'Activo' o 'Inactivo'.")
            self._estado = valor

