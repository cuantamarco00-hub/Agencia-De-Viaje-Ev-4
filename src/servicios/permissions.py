from dominio.user import ROLE_ADMIN, ROLE_CLIENT, ROLES


def require_session(session):
    """Check the session dict created at login: {'user_id', 'role', 'name'}."""
    if not isinstance(session, dict):
        raise PermissionError("Inicie sesión para continuar.")
    if session.get("role") not in ROLES:
        raise PermissionError("Acceso no permitido.")
    user_id = session.get("user_id")
    if type(user_id) is not int or user_id <= 0:
        raise PermissionError("Sesión inválida.")


def require_admin(session):
    require_session(session)
    if session["role"] != ROLE_ADMIN:
        raise PermissionError("Esta acción es solo para el administrador.")


def require_client(session):
    require_session(session)
    if session["role"] != ROLE_CLIENT:
        raise PermissionError("Esta acción es solo para clientes.")


def require_owner_or_admin(session, owner_id):
    """A client only reaches its own data; the administrator reaches all."""
    require_session(session)
    if session["role"] != ROLE_ADMIN and session["user_id"] != owner_id:
        raise PermissionError("No tiene permiso para ver esta información.")
