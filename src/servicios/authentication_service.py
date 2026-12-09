from dominio.security import hash_password, verify_password
from dominio.user import ROLE_ADMIN, ROLE_CLIENT, User
from dominio.validation import validate_email, validate_password
from persistencia.connection import DataIntegrityError
from persistencia.user_dao import UserDAO

BAD_LOGIN = "Correo o contraseña incorrectos."


def register_client(name, email, password):
    """Self-registration: always creates a client, never an administrator."""
    validate_password(password)
    user = User(name, email, hash_password(password), ROLE_CLIENT)
    if UserDAO.get_by_email(user.email):
        raise ValueError("Ese correo ya está registrado.")
    try:
        return UserDAO.create(user)
    except DataIntegrityError:
        raise ValueError("Ese correo ya está registrado.")


def create_admin(name, email, password):
    """Used only by the seed script (administrators cannot self-register)."""
    validate_password(password)
    user = User(name, email, hash_password(password), ROLE_ADMIN)
    if UserDAO.get_by_email(user.email):
        return None
    return UserDAO.create(user)


def login(email, password):
    """Return the session dict or fail with the same message for any wrong credential."""
    try:
        email = validate_email(email)
    except ValueError:
        raise ValueError(BAD_LOGIN)
    user = UserDAO.get_by_email(email)
    if user is None or not verify_password(str(password), user.password_hash):
        raise ValueError(BAD_LOGIN)
    return {"user_id": user.id, "role": user.role, "name": user.name}
