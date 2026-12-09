from dominio.user import User
from persistencia.base_dao import BaseDAO, to_text

COLUMNS = "id, name, email, password_hash, role, created_at"

def _to_user(row):
    return User(row[1], row[2], row[3], row[4], id=row[0], created_at=to_text(row[5]))


class UserDAO(BaseDAO):
    @staticmethod
    def create(user, conn=None):
        sql = "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)"
        last_id, _ = UserDAO.write(sql, (user.name, user.email, user.password_hash, user.role), conn)
        user.id = last_id
        return last_id

    @staticmethod
    def get_by_email(email):
        rows = UserDAO.read(f"SELECT {COLUMNS} FROM users WHERE email = ?", (email,))
        return _to_user(rows[0]) if rows else None

    @staticmethod
    def get_by_id(user_id):
        rows = UserDAO.read(f"SELECT {COLUMNS} FROM users WHERE id = ?", (user_id,))
        return _to_user(rows[0]) if rows else None
