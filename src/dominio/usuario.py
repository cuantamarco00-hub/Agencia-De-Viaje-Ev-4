class usuario:
    MIN_USUARIO = 3
    MAX_USUARIO = 40
    MIN_CLAVE = 6
    ROL_ADMIN = "Administrador"
    ROL_USUARIO = "Usuario"
    ROL = (ROL_ADMIN, ROL_USUARIO)

    
    def __init__(self, nombre_usuario, password_hash, apellido, correo, contrasena, rol=ROL_USUARIO):
        if type(nombre_usuario) is not str:
            raise TypeError("El nombre de usuario debe ser una cadena de texto.")
        if len(nombre_usuario) < self.MIN_USUARIO:
            raise ValueError("El nombre de usuario debe tener al menos 3 caracteres.")
        if len(nombre_usuario) > self.MAX_USUARIO:
            raise ValueError("El nombre de usuario no puede tener más de 40 caracteres.")
        self.nombre_usuario = nombre_usuario
        self.password_hash = password_hash
        self.apellido = apellido
        self.correo = correo
        self.contrasena = contrasena

    @classmethod
    def validar_rol(cls, rol):
        if rol not in cls.ROL:
            raise ValueError(f"El rol debe ser uno de los siguientes: {cls.ROL}.")
        return rol

    @classmethod
    def normalizar_usuario(cls, nombre):
        if not isinstance(nombre, str):
            raise TypeError("El usuario debe ser texto.")
        nombre = nombre.strip().lower()
        if not cls.MIN_USUARIO <= len(nombre) <= cls.MAX_USUARIO:
            raise ValueError("Usuario fuera del largo permitido.")
        if not all(c.isascii() and (c.isalnum() or c == "_")
        for c in nombre):
            raise ValueError("Use letras ASCII, números o guion bajo.")
        return nombre
    
    @classmethod
    def validar_clave(cls, clave):
        if not isinstance(clave, str):
            raise TypeError("La contraseña debe ser texto.")
        if len(clave) < cls.MIN_CLAVE:
            raise ValueError(
                f"Use al menos {cls.MIN_CLAVE} caracteres."
            )
        return clave # Sin strip, lower ni truncado.