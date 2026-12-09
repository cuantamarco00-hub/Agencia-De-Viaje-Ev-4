from dominio.validation import validate_email, validate_text

ROLE_ADMIN = "admin"
ROLE_CLIENT = "client"
ROLES = (ROLE_ADMIN, ROLE_CLIENT)


class User:
    def __init__(self, name, email, password_hash, role=ROLE_CLIENT, id=None, created_at=None):
        self.id = id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.created_at = None if created_at is None else str(created_at)

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = validate_text(value, "El nombre", 100, 2)

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        self._email = validate_email(value)

    @property
    def password_hash(self):
        return self._password_hash

    @password_hash.setter
    def password_hash(self, value):
        # Guarantees a bcrypt hash is stored and never a plain password (RNF-01).
        if not isinstance(value, str) or not value.startswith("$2"):
            raise ValueError("La contraseña debe guardarse como hash bcrypt.")
        self._password_hash = value

    @property
    def role(self):
        return self._role

    @role.setter
    def role(self, value):
        if value not in ROLES:
            raise ValueError(f"El rol debe ser uno de: {', '.join(ROLES)}.")
        self._role = value

    @property
    def is_admin(self):
        return self._role == ROLE_ADMIN
