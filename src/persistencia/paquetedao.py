from dominio.paquetes import paquete
from persistencia.base_dao import BaseDAO

columnas = "id, nombre, descripcion, precio, fecha_inicio, fecha_fin"

class PaqueteDAO(BaseDAO):
    @staticmethod
    def crear_paquete(paquete):
        """Crea un nuevo paquete en la base de datos."""
        sql = f"INSERT INTO paquetes ({columnas}) VALUES (?, ?, ?, ?, ?, ?)"
        parametros = (paquete.id_paquete, paquete.nombre, paquete.descripcion, paquete.precio, paquete.fecha_inicio, paquete.fecha_fin)
        return PaqueteDAO._escribir(sql, parametros)

    @staticmethod
    def obtener_paquete_por_id(id):
        """Devuelve un objeto Paquete si existe, o None si no."""
        sql = f"SELECT {columnas} FROM paquetes WHERE id = ?"
        filas = PaqueteDAO._leer(sql, (id,))
        if filas:
            fila = filas[0]
            return paquete(*fila)
        return None

    @staticmethod
    def actualizar_paquete(paquete):
        """Actualiza un paquete existente en la base de datos."""
        sql = f"UPDATE paquetes SET nombre = ?, descripcion = ?, precio = ?, fecha_inicio = ?, fecha_fin = ? WHERE id = ?"
        parametros = (paquete.nombre, paquete.descripcion, paquete.precio, paquete.fecha_inicio, paquete.fecha_fin, paquete.id_paquete)
        return PaqueteDAO._escribir(sql, parametros)

    @staticmethod
    def eliminar_paquete(id):
        """Elimina un paquete de la base de datos."""
        sql = "DELETE FROM paquetes WHERE id = ?"
        return PaqueteDAO._escribir(sql, (id,))

    @staticmethod
    def listar_paquetes():
        """Devuelve una lista de todos los paquetes en la base de datos."""
        sql = f"SELECT {columnas} FROM paquetes"
        filas = PaqueteDAO._leer(sql)
        return [paquete(*fila) for fila in filas]