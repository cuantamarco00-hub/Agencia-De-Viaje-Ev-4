from dominio.destino import destino
from persistencia.base_dao import BaseDAO

columnas = "id, nombre, descripcion, precio, fecha_inicio, fecha_fin"

class DestinoDAO(BaseDAO):
    @staticmethod
    def crear_destino(destino):
        """Crea un nuevo destino en la base de datos."""
        sql = f"INSERT INTO destinos ({columnas}) VALUES (?, ?, ?, ?, ?, ?)"
        parametros = (destino.id, destino.nombre, destino.descripcion, destino.precio, destino.fecha_inicio, destino.fecha_fin)
        return DestinoDAO._escribir(sql, parametros)

    @staticmethod
    def obtener_destino_por_id(id):
        """Devuelve un objeto Destino si existe, o None si no."""
        sql = f"SELECT {columnas} FROM destinos WHERE id = ?"
        filas = DestinoDAO._leer(sql, (id,))
        if filas:
            fila = filas[0]
            return destino(*fila)
        return None

    @staticmethod
    def actualizar_destino(destino):
        """Actualiza un destino existente en la base de datos."""
        sql = f"UPDATE destinos SET nombre = ?, descripcion = ?, precio = ?, fecha_inicio = ?, fecha_fin = ? WHERE id = ?"
        parametros = (destino.nombre, destino.descripcion, destino.precio, destino.fecha_inicio, destino.fecha_fin, destino.id)
        return DestinoDAO._escribir(sql, parametros)

    @staticmethod
    def eliminar_destino(id):
        """Elimina un destino de la base de datos."""
        sql = "DELETE FROM destinos WHERE id = ?"
        return DestinoDAO._escribir(sql, (id,))

    @staticmethod
    def listar_destinos():
        """Devuelve una lista de todos los destinos en la base de datos."""
        sql = f"SELECT {columnas} FROM destinos"
        filas = DestinoDAO._leer(sql)
        return [destino(*fila) for fila in filas]