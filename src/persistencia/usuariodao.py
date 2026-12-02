from dominio.usuario import Usuario
from persistencia.base_dao import BaseDAO

columnas = "nombre_usuario, password_hash, apellido, correo, contrasena, rol"

class UsuarioDAO(BaseDAO):
    @staticmethod
    def crear_usuario(usuario):
        """Crea un nuevo usuario en la base de datos."""
        sql = f"INSERT INTO usuarios ({columnas}) VALUES (?, ?, ?, ?, ?, ?)"
        parametros = (usuario.nombre_usuario, usuario.password_hash, usuario.apellido, usuario.correo, usuario.contrasena, usuario.rol)
        return UsuarioDAO._escribir(sql, parametros)

    @staticmethod
    def obtener_usuario_por_nombre(nombre_usuario):
        """Devuelve un objeto Usuario si existe, o None si no."""
        sql = f"SELECT {columnas} FROM usuarios WHERE nombre_usuario = ?"
        filas = UsuarioDAO._leer(sql, (nombre_usuario,))
        if filas:
            fila = filas[0]
            return Usuario(*fila)
        return None