class destino:
    def __init__(self, nombre, descripcion, precio):
        self.registrar_destino(nombre, descripcion, precio)
        self.id = None  # Inicializa el atributo id como None
        self.modificar_destino(nombre, descripcion, precio)
        self.eliminar_destino()
        self.listar_destinos()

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