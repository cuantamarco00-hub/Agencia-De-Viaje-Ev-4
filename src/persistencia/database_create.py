import os
import sys
from persistencia.connection import ROOT, get_engine, open_connection


SQL_SQLITE = [
    # ---------- users ----------
    """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'client' CHECK (role IN ('admin', 'client')),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    # ---------- destinations ----------
    # active = 1 (se ofrece) / 0 (retirado, se conserva por el historial)
    """
    CREATE TABLE IF NOT EXISTS destinations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        city TEXT NOT NULL,
        country TEXT NOT NULL,
        description TEXT,
        base_cost INTEGER NOT NULL CHECK (base_cost >= 0),
        active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
        UNIQUE (name, country)
    )
    """,
    # ---------- packages ----------
    """
    CREATE TABLE IF NOT EXISTS packages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        description TEXT
    )
    """,
    # ---------- package_destinations (destinos de un paquete, en orden de visita) ----------
    """
    CREATE TABLE IF NOT EXISTS package_destinations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        package_id INTEGER NOT NULL,
        destination_id INTEGER NOT NULL,
        visit_order INTEGER NOT NULL CHECK (visit_order >= 1),
        FOREIGN KEY (package_id) REFERENCES packages(id),
        FOREIGN KEY (destination_id) REFERENCES destinations(id),
        UNIQUE (package_id, visit_order),
        UNIQUE (package_id, destination_id)
    )
    """,
    # ---------- package_departures (cada fecha de salida, con precio y cupos propios) ----------
    """
    CREATE TABLE IF NOT EXISTS package_departures (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        package_id INTEGER NOT NULL,
        start_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        price INTEGER NOT NULL CHECK (price >= 0),
        total_seats INTEGER NOT NULL CHECK (total_seats > 0),
        FOREIGN KEY (package_id) REFERENCES packages(id),
        CHECK (end_date >= start_date)
    )
    """,
    # ---------- reservations ----------
    """
    CREATE TABLE IF NOT EXISTS reservations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        departure_id INTEGER NOT NULL,
        reservation_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        total_price INTEGER NOT NULL CHECK (total_price >= 0),
        status TEXT NOT NULL DEFAULT 'pending'
            CHECK (status IN ('pending', 'confirmed', 'cancelled')),
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (departure_id) REFERENCES package_departures(id)
    )
    """,
    # ---------- passengers ----------
    """
    CREATE TABLE IF NOT EXISTS passengers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reservation_id INTEGER NOT NULL,
        full_name TEXT NOT NULL,
        document TEXT NOT NULL,
        FOREIGN KEY (reservation_id) REFERENCES reservations(id),
        UNIQUE (reservation_id, document)
    )
    """,
    # ---------- passenger_progress (avance de cada pasajero por las etapas del viaje) ----------
    """
    CREATE TABLE IF NOT EXISTS passenger_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        passenger_id INTEGER NOT NULL,
        stage_id INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending'
            CHECK (status IN ('pending', 'in_progress', 'completed')),
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_by INTEGER NOT NULL,
        FOREIGN KEY (passenger_id) REFERENCES passengers(id),
        FOREIGN KEY (stage_id) REFERENCES package_destinations(id),
        FOREIGN KEY (updated_by) REFERENCES users(id),
        UNIQUE (passenger_id, stage_id)
    )
    """,
]

SQL_MYSQL = [
    # ---------- users ----------
    """
    CREATE TABLE IF NOT EXISTS users (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(150) NOT NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        role VARCHAR(20) NOT NULL DEFAULT 'client',
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        CHECK (role IN ('admin', 'client'))
    )
    """,
    # ---------- destinations ----------
    """
    CREATE TABLE IF NOT EXISTS destinations (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(100) NOT NULL,
        city VARCHAR(100) NOT NULL,
        country VARCHAR(100) NOT NULL,
        description TEXT,
        base_cost INT NOT NULL,
        active TINYINT NOT NULL DEFAULT 1,
        UNIQUE KEY uq_destination (name, country),
        CHECK (base_cost >= 0),
        CHECK (active IN (0, 1))
    )
    """,
    # ---------- packages ----------
    """
    CREATE TABLE IF NOT EXISTS packages (
        id INT PRIMARY KEY AUTO_INCREMENT,
        name VARCHAR(100) NOT NULL UNIQUE,
        description TEXT
    )
    """,
    # ---------- package_destinations ----------
    """
    CREATE TABLE IF NOT EXISTS package_destinations (
        id INT PRIMARY KEY AUTO_INCREMENT,
        package_id INT NOT NULL,
        destination_id INT NOT NULL,
        visit_order INT NOT NULL,
        FOREIGN KEY (package_id) REFERENCES packages(id),
        FOREIGN KEY (destination_id) REFERENCES destinations(id),
        UNIQUE KEY uq_package_order (package_id, visit_order),
        UNIQUE KEY uq_package_destination (package_id, destination_id),
        CHECK (visit_order >= 1)
    )
    """,
    # ---------- package_departures ----------
    """
    CREATE TABLE IF NOT EXISTS package_departures (
        id INT PRIMARY KEY AUTO_INCREMENT,
        package_id INT NOT NULL,
        start_date DATE NOT NULL,
        end_date DATE NOT NULL,
        price INT NOT NULL,
        total_seats INT NOT NULL,
        FOREIGN KEY (package_id) REFERENCES packages(id),
        CHECK (price >= 0),
        CHECK (total_seats > 0),
        CHECK (end_date >= start_date)
    )
    """,
    # ---------- reservations ----------
    """
    CREATE TABLE IF NOT EXISTS reservations (
        id INT PRIMARY KEY AUTO_INCREMENT,
        user_id INT NOT NULL,
        departure_id INT NOT NULL,
        reservation_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        total_price INT NOT NULL,
        status VARCHAR(20) NOT NULL DEFAULT 'pending',
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (departure_id) REFERENCES package_departures(id),
        CHECK (total_price >= 0),
        CHECK (status IN ('pending', 'confirmed', 'cancelled'))
    )
    """,
    # ---------- passengers ----------
    """
    CREATE TABLE IF NOT EXISTS passengers (
        id INT PRIMARY KEY AUTO_INCREMENT,
        reservation_id INT NOT NULL,
        full_name VARCHAR(150) NOT NULL,
        document VARCHAR(30) NOT NULL,
        FOREIGN KEY (reservation_id) REFERENCES reservations(id),
        UNIQUE KEY uq_reservation_document (reservation_id, document)
    )
    """,
    # ---------- passenger_progress ----------
    """
    CREATE TABLE IF NOT EXISTS passenger_progress (
        id INT PRIMARY KEY AUTO_INCREMENT,
        passenger_id INT NOT NULL,
        stage_id INT NOT NULL,
        status VARCHAR(20) NOT NULL DEFAULT 'pending',
        updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_by INT NOT NULL,
        FOREIGN KEY (passenger_id) REFERENCES passengers(id),
        FOREIGN KEY (stage_id) REFERENCES package_destinations(id),
        FOREIGN KEY (updated_by) REFERENCES users(id),
        UNIQUE KEY uq_passenger_stage (passenger_id, stage_id),
        CHECK (status IN ('pending', 'in_progress', 'completed'))
    )
    """,
]

# Para borrar: primero las que tienen FK, al final las que no dependen de nadie.
TABLES_TO_DROP = [
    "passenger_progress",
    "passengers",
    "reservations",
    "package_departures",
    "package_destinations",
    "packages",
    "destinations",
    "users",
]


def create_tables():
    """Create all tables (IF NOT EXISTS) for the engine selected in .env."""
    statements = SQL_SQLITE if get_engine() == "sqlite" else SQL_MYSQL
    conn = open_connection()
    try:
        cursor = conn.cursor()
        for statement in statements:
            cursor.execute(statement)
        conn.commit()
    finally:
        conn.close()


def reset_tables():
    """Drop every table (and its data) and create them again."""
    mysql = get_engine() != "sqlite"
    conn = open_connection()
    try:
        cursor = conn.cursor()
        if mysql:
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        for table in TABLES_TO_DROP:
            cursor.execute(f"DROP TABLE IF EXISTS {table}")
        if mysql:
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conn.commit()
    finally:
        conn.close()
    create_tables()


def export_sql(folder):
    """Write the physical model scripts for both engines (docs/sql)."""
    os.makedirs(folder, exist_ok=True)
    for name, statements in (("schema_sqlite.sql", SQL_SQLITE), ("schema_mysql.sql", SQL_MYSQL)):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as file:
            file.write("-- Viajes Aventura - physical model v2 (%s)\n\n" % name[7:-4])
            for statement in statements:
                lines = [line for line in statement.strip("\n").split("\n")]
                text = "\n".join(line[4:] if line.startswith("    ") else line for line in lines)
                file.write(text.rstrip() + ";\n\n")


if __name__ == "__main__":
    try:
        action = sys.argv[1] if len(sys.argv) > 1 else "create"
        if action == "reset":
            reset_tables()
            print("Tablas borradas y creadas de nuevo.")
        elif action == "export":
            export_sql(os.path.join(ROOT, "docs", "sql"))
            print("Scripts SQL exportados a docs/sql.")
        else:
            create_tables()
            print("Base de datos preparada correctamente.")
    except ConnectionError as error:
        print(error)
