"""Low‑level MySQL connection helpers for the SDG 13 app.

Most of the application talks to the database through
``data_manager.py``; this file just provides small helpers to obtain a
raw ``mysql.connector`` connection, with and without a pre‑selected
database.
"""

import mysql.connector
from mysql.connector import Error

# Database Configuration used by the rest of the project.
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "sdg13",
}


def get_connection():
    """Get a connection to the ``sdg13`` database.

    Raises a RuntimeError with a friendly message if the local MySQL
    service (for example from XAMPP) is not running.
    """

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:  # pragma: no cover - environment dependent
        raise RuntimeError(
            "Unable to connect to MySQL database 'sdg13'. Ensure XAMPP MySQL is running.\n"
            f"Error: {e}"
        )


def get_connection_no_db():
    """Get a connection without selecting a database.

    This is mainly used when creating the ``sdg13`` schema itself.
    """

    config = DB_CONFIG.copy()
    config.pop("database")
    try:
        conn = mysql.connector.connect(**config)
        return conn
    except Error as e:  # pragma: no cover - environment dependent
        raise RuntimeError(
            "Unable to connect to MySQL server. Ensure XAMPP MySQL is running.\n"
            f"Error: {e}"
        )
