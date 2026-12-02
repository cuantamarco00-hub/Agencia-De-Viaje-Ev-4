from dominio.pasajeros import pasajeros
from persistencia.base_dao import BaseDAO

columnas = "id, nombre, email, telefono"

class PasajeroDAO(BaseDAO):
    @staticmethod
    def crear_pasajero(pasajero):
        """Crea un nuevo pasajero en la base de datos."""
        sql = f"INSERT INTO pasajeros ({columnas}) VALUES (?, ?, ?, ?)"
        parametros = (pasajero.id_pasajero, pasajero.nombre, pasajero.email, pasajero.telefono)
        return PasajeroDAO._escribir(sql, parametros)

    @staticmethod
    def obtener_pasajero_por_id(id):
        """Devuelve un objeto Pasajero si existe, o None si no."""
        sql = f"SELECT {columnas} FROM pasajeros WHERE id = ?"
        filas = PasajeroDAO._leer(sql, (id,))
        if filas:
            fila = filas[0]
            return pasajeros(*fila)
        return None

    @staticmethod
    def actualizar_pasajero(pasajero):
        """Actualiza un pasajero existente en la base de datos."""
        sql = f"UPDATE pasajeros SET nombre = ?, email = ?, telefono = ? WHERE id = ?"
        parametros = (pasajero.nombre, pasajero.email, pasajero.telefono, pasajero.id_pasajero)
        return PasajeroDAO._escribir(sql, parametros)

    @staticmethod
    def eliminar_pasajero(id):
        """Elimina un pasajero de la base de datos."""
        sql = "DELETE FROM pasajeros WHERE id = ?"
        return PasajeroDAO._escribir(sql, (id,))

    @staticmethod
    def listar_pasajeros():
        """Devuelve una lista de todos los pasajeros en la base de datos."""
        sql = f"SELECT {columnas} FROM pasajeros"
        filas = PasajeroDAO._leer(sql)
        return [pasajeros(*fila) for fila in filas]