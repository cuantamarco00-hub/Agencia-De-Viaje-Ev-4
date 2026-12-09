import re
from datetime import date

MIN_PASSWORD_LEN = 8
MAX_PASSWORD_LEN = 64  # bcrypt only reads the first 72 bytes


def validate_text(value, field="El texto", max_len=100, min_len=1):
    text = "" if value is None else str(value).strip()
    if not text:
        raise ValueError(f"{field} no puede estar vacío.")
    if len(text) < min_len:
        raise ValueError(f"{field} debe tener al menos {min_len} caracteres.")
    if len(text) > max_len:
        raise ValueError(f"{field} no puede tener más de {max_len} caracteres ({len(text)} ingresados).")
    return text


def validate_optional_text(value, field="El texto", max_len=255):
    if value is None or str(value).strip() == "":
        return None
    return validate_text(value, field, max_len)


def validate_int(value, field="El valor", minimum=0):
    if isinstance(value, bool):
        raise ValueError(f"{field} debe ser un número entero.")
    try:
        number = int(str(value).strip())
    except (ValueError, TypeError):
        raise ValueError(f"{field} debe ser un número entero (sin puntos ni comas).")
    if number < minimum:
        raise ValueError(f"{field} debe ser mayor o igual que {minimum}.")
    return number


def validate_id(value, field="El ID"):
    return validate_int(value, field, minimum=1)


def validate_email(value):
    email = validate_text(value, "El correo", 150).lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("El correo no tiene un formato válido (ej: nombre@correo.cl).")
    return email


def validate_date(value, field="La fecha"):
    """Accept a date object or text AAAA-MM-DD. Returns a date."""
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError:
        raise ValueError(f"{field} debe tener formato AAAA-MM-DD (ej: 2026-03-15).")


def validate_date_range(start, end):
    start_date = validate_date(start, "La fecha de inicio")
    end_date = validate_date(end, "La fecha de término")
    if end_date < start_date:
        raise ValueError("La fecha de término no puede ser anterior a la fecha de inicio.")
    return start_date, end_date


def validate_document(value):
    document = validate_text(value, "El documento", 20).replace(".", "").upper()
    if not re.fullmatch(r"[0-9A-Z-]{5,15}", document):
        raise ValueError("El documento debe tener entre 5 y 15 letras, números o guion.")
    return document


def validate_password(value):
    if not isinstance(value, str):
        raise ValueError("La contraseña debe ser texto.")
    if not MIN_PASSWORD_LEN <= len(value) <= MAX_PASSWORD_LEN:
        raise ValueError(f"La contraseña debe tener entre {MIN_PASSWORD_LEN} y {MAX_PASSWORD_LEN} caracteres.")
    if not any(c.isalpha() for c in value) or not any(c.isdigit() for c in value):
        raise ValueError("La contraseña debe incluir al menos una letra y un número.")
    return value  # never strip / lower / truncate a password
