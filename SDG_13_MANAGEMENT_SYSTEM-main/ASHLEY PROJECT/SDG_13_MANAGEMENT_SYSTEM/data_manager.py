"""Database-backed data manager for the Climate Action desktop app."""

from __future__ import annotations

import datetime as dt
import json
import os
import uuid
import warnings
from contextlib import contextmanager
from typing import Dict, List, Optional, Tuple

import mysql.connector
from mysql.connector import Error, IntegrityError
import pandas as pd
from pandas import Timestamp

# Suppress pandas SQLAlchemy warnings
warnings.filterwarnings('ignore', message='.*pandas only supports SQLAlchemy.*')

BUCKET_RENEWABLE = "renewable_energy"
BUCKET_COMMUNITIES = "communities"
BUCKET_CARBON = "carbon_ideas"
BUCKET_GREENER = "greener_planet"
BUCKET_SOLUTIONS = "climate_solutions"
BUCKET_ACTIONS = "actions"
BUCKET_GOALS = "goals"
BUCKET_COMPLETED = "completed"

SUGGESTION_BUCKETS = {
    BUCKET_RENEWABLE,
    BUCKET_COMMUNITIES,
    BUCKET_CARBON,
    BUCKET_GREENER,
    BUCKET_SOLUTIONS,
}

USER_BUCKETS = [
    BUCKET_RENEWABLE,
    BUCKET_COMMUNITIES,
    BUCKET_CARBON,
    BUCKET_GREENER,
    BUCKET_SOLUTIONS,
    BUCKET_ACTIONS,
    BUCKET_GOALS,
    BUCKET_COMPLETED,
]

CATEGORY_BUCKETS = {
    "renewable": BUCKET_RENEWABLE,
    "communities": BUCKET_COMMUNITIES,
    "carbon": BUCKET_CARBON,
    "greener": BUCKET_GREENER,
    "solutions": BUCKET_SOLUTIONS,
}

DB_HOST = os.getenv("CLIMATE_DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("CLIMATE_DB_PORT", "3306"))
DB_USER = os.getenv("CLIMATE_DB_USER", "root")
DB_PASSWORD = os.getenv("CLIMATE_DB_PASSWORD", "")
DB_NAME = os.getenv("CLIMATE_DB_NAME", "climate_action_hub")

_SCHEMA_READY = False


@contextmanager
def _connection(include_database: bool = True):
    config = {
        "host": DB_HOST,
        "port": DB_PORT,
        "user": DB_USER,
        "password": DB_PASSWORD,
    }
    if include_database:
        config["database"] = DB_NAME
    conn = mysql.connector.connect(**config)
    try:
        yield conn
    finally:
        conn.close()


def _lazy_init() -> None:
    global _SCHEMA_READY
    if _SCHEMA_READY:
        return
    _ensure_schema()
    _SCHEMA_READY = True


def _ensure_schema() -> None:
    try:
        with _connection(include_database=False) as conn:
            cursor = conn.cursor()
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            conn.commit()
            cursor.close()
    except Error as exc:
        raise RuntimeError(
            "Unable to connect to MySQL. Verify XAMPP MySQL is running and credentials are correct."
        ) from exc

    table_statements = [
        """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(64) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            email VARCHAR(128) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB
        """,
        """
        CREATE TABLE IF NOT EXISTS user_suggestions (
            id CHAR(32) PRIMARY KEY,
            user_id INT NOT NULL,
            bucket VARCHAR(32) NOT NULL,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            contact VARCHAR(120),
            action_type VARCHAR(32),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_suggestions_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_suggestions_user_bucket (user_id, bucket)
        ) ENGINE=InnoDB
        """,
        """
        CREATE TABLE IF NOT EXISTS user_actions (
            id CHAR(32) PRIMARY KEY,
            user_id INT NOT NULL,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            status VARCHAR(20) NOT NULL DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_actions_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_actions_user (user_id)
        ) ENGINE=InnoDB
        """,
        """
        CREATE TABLE IF NOT EXISTS user_goals (
            id CHAR(32) PRIMARY KEY,
            user_id INT NOT NULL,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            status VARCHAR(20) NOT NULL DEFAULT 'active',
            target_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_goals_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_goals_user (user_id)
        ) ENGINE=InnoDB
        """,
        """
        CREATE TABLE IF NOT EXISTS completed_items (
            id CHAR(32) PRIMARY KEY,
            user_id INT NOT NULL,
            related_id CHAR(32),
            title VARCHAR(255) NOT NULL,
            description TEXT,
            source VARCHAR(32) NOT NULL,
            payload TEXT,
            completed_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_completed_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_completed_user (user_id),
            INDEX idx_completed_source (source)
        ) ENGINE=InnoDB
        """,
    ]

    with _connection() as conn:
        cursor = conn.cursor()
        for statement in table_statements:
            cursor.execute(statement)

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM information_schema.columns
            WHERE table_schema = %s AND table_name = 'user_suggestions' AND column_name = 'action_type'
            """,
            (DB_NAME,),
        )
        needs_column = cursor.fetchone()
        if not needs_column or int(needs_column[0]) == 0:
            cursor.execute("ALTER TABLE user_suggestions ADD COLUMN action_type VARCHAR(32) NULL AFTER contact")
        conn.commit()
        cursor.close()


def _execute(query: str, params: Tuple = ()) -> int:
    _lazy_init()
    with _connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        rowcount = cursor.rowcount
        cursor.close()
    return rowcount


def _fetch_dataframe(query: str, params: Tuple = ()) -> pd.DataFrame:
    _lazy_init()
    with _connection() as conn:
        return pd.read_sql(query, conn, params=params)


def _fetch_scalar(query: str, params: Tuple = ()) -> int:
    _lazy_init()
    with _connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        cursor.close()
    return int(row[0]) if row and row[0] is not None else 0


def _get_user_id(username: str) -> int:
    df = _fetch_dataframe(
        "SELECT id FROM users WHERE username = %s LIMIT 1",
        (username,),
    )
    if df.empty:
        raise ValueError("User not found")
    return int(df.iloc[0]["id"])


def _generate_id() -> str:
    return uuid.uuid4().hex


def _to_iso(value):
    if isinstance(value, Timestamp):
        return value.to_pydatetime().isoformat()
    if isinstance(value, dt.datetime):
        return value.isoformat()
    if isinstance(value, dt.date):
        return value.isoformat()
    return value


def _records(df: pd.DataFrame) -> List[Dict]:
    rows = df.to_dict(orient="records")
    for row in rows:
        for key, value in list(row.items()):
            row[key] = _to_iso(value)
    return rows


def register_user(username: str, password: str, email: str) -> None:
    if not username:
        raise ValueError("Username is required")
    if not password:
        raise ValueError("Password is required")
    if not email:
        raise ValueError("Email is required")
    try:
        _execute(
            "INSERT INTO users (username, password, email) VALUES (%s, %s, %s)",
            (username.strip(), password, email.strip()),
        )
    except IntegrityError as exc:
        raise ValueError("Username already exists") from exc


def authenticate_user(username: str, password: str) -> bool:
    df = _fetch_dataframe(
        "SELECT password FROM users WHERE username = %s LIMIT 1",
        (username,),
    )
    if df.empty:
        return False
    return df.iloc[0]["password"] == password


def get_user_profile(username: str) -> Optional[Dict]:
    user_df = _fetch_dataframe(
        "SELECT id, username, password, email, created_at FROM users WHERE username = %s LIMIT 1",
        (username,),
    )
    if user_df.empty:
        return None

    user_row = user_df.to_dict(orient="records")[0]
    user_id = int(user_row["id"])
    profile = {
        "password": user_row["password"],
        "email": user_row["email"],
        "created_at": _to_iso(user_row.get("created_at")),
        "suggestions": {bucket: [] for bucket in SUGGESTION_BUCKETS},
        BUCKET_ACTIONS: [],
        BUCKET_GOALS: [],
        BUCKET_COMPLETED: [],
    }

    suggestions_df = _fetch_dataframe(
        "SELECT id, bucket, title, description, contact, action_type, created_at FROM user_suggestions WHERE user_id = %s ORDER BY created_at DESC",
        (user_id,),
    )
    for record in _records(suggestions_df):
        bucket = record.pop("bucket")
        record_type = record.pop("action_type", None) or ""
        record["type"] = record_type or bucket
        record["description"] = record.get("description", "") or ""
        record["contact"] = record.get("contact", "") or ""
        if bucket == BUCKET_COMMUNITIES:
            record.setdefault("name", record.get("title", ""))
        profile["suggestions"].setdefault(bucket, []).append(record)

    actions_df = _fetch_dataframe(
        "SELECT id, title, description, status, created_at FROM user_actions WHERE user_id = %s ORDER BY created_at DESC",
        (user_id,),
    )
    profile[BUCKET_ACTIONS] = _records(actions_df)

    goals_df = _fetch_dataframe(
        "SELECT id, title, description, status, target_date, created_at FROM user_goals WHERE user_id = %s ORDER BY created_at DESC",
        (user_id,),
    )
    profile[BUCKET_GOALS] = _records(goals_df)

    completed_df = _fetch_dataframe(
        "SELECT id, related_id, title, description, source, payload, completed_on FROM completed_items WHERE user_id = %s ORDER BY completed_on DESC",
        (user_id,),
    )
    completed_records: List[Dict] = []
    for record in _records(completed_df):
        payload = record.pop("payload", None)
        if payload:
            try:
                payload_data = json.loads(payload)
                if isinstance(payload_data, dict):
                    for key, value in payload_data.items():
                        record.setdefault(key, value)
            except json.JSONDecodeError:
                pass
        completed_records.append(record)

    profile[BUCKET_COMPLETED] = completed_records
    return profile


def update_user_email(username: str, email: str) -> None:
    user_id = _get_user_id(username)
    _execute(
        "UPDATE users SET email = %s WHERE id = %s",
        (email.strip(), user_id),
    )


def add_category_idea(
    username: str,
    bucket: str,
    title: str,
    description: str,
    *,
    contact: str = "",
    type: str = "",
) -> Dict:
    if bucket not in SUGGESTION_BUCKETS:
        raise ValueError("Unsupported category bucket")
    user_id = _get_user_id(username)
    cleaned_title = title.strip()
    cleaned_description = description.strip()
    cleaned_contact = contact.strip()
    entry_id = _generate_id()
    _execute(
        "INSERT INTO user_suggestions (id, user_id, bucket, title, description, contact, action_type) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (
            entry_id,
            user_id,
            bucket,
            cleaned_title,
            cleaned_description or None,
            cleaned_contact or None,
            (type or "").strip() or None,
        ),
    )
    entry = {
        "id": entry_id,
        "title": cleaned_title,
        "description": cleaned_description,
        "contact": cleaned_contact,
        "type": (type or "").strip() or bucket,
        "created_at": dt.datetime.utcnow().isoformat(),
    }
    if bucket == BUCKET_COMMUNITIES:
        entry["name"] = cleaned_title
    return entry


def add_renewable_suggestion(username: str, title: str, description: str) -> Dict:
    return add_category_idea(username, BUCKET_RENEWABLE, title, description)


def add_renewable_idea(username: str, title: str, description: str) -> Dict:
    return add_renewable_suggestion(username, title, description)


def add_community_group(username: str, name: str, contact: str, description: str) -> Dict:
    return add_category_idea(username, BUCKET_COMMUNITIES, name, description, contact=contact)


def add_action_plan(username: str, title: str, description: str) -> Dict:
    user_id = _get_user_id(username)
    entry_id = _generate_id()
    cleaned_title = title.strip()
    cleaned_description = description.strip()
    _execute(
        "INSERT INTO user_actions (id, user_id, title, description) VALUES (%s, %s, %s, %s)",
        (entry_id, user_id, cleaned_title, cleaned_description or None),
    )
    return {
        "id": entry_id,
        "title": cleaned_title,
        "description": cleaned_description,
        "status": "pending",
        "created_at": dt.datetime.utcnow().isoformat(),
    }


def add_goal(username: str, title: str, description: str, target_date: Optional[str] = None) -> Dict:
    user_id = _get_user_id(username)
    entry_id = _generate_id()
    cleaned_title = title.strip()
    cleaned_description = description.strip()
    cleaned_target = target_date.strip() if target_date else None
    _execute(
        "INSERT INTO user_goals (id, user_id, title, description, target_date) VALUES (%s, %s, %s, %s, %s)",
        (entry_id, user_id, cleaned_title, cleaned_description or None, cleaned_target or None),
    )
    return {
        "id": entry_id,
        "title": cleaned_title,
        "description": cleaned_description,
        "status": "active",
        "target_date": cleaned_target or "",
        "created_at": dt.datetime.utcnow().isoformat(),
    }


def _store_completed(user_id: int, source: str, item: Dict) -> None:
    payload = json.dumps({key: _to_iso(value) for key, value in item.items()})
    _execute(
        "INSERT INTO completed_items (id, user_id, related_id, title, description, source, payload) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (
            _generate_id(),
            user_id,
            item.get("id"),
            item.get("title", ""),
            item.get("description", ""),
            source,
            payload,
        ),
    )


def mark_action_completed(username: str, item_id: str) -> bool:
    user_id = _get_user_id(username)
    df = _fetch_dataframe(
        "SELECT id, title, description, status, created_at FROM user_actions WHERE user_id = %s AND id = %s LIMIT 1",
        (user_id, item_id),
    )
    if df.empty:
        return False
    record = _records(df)[0]
    deleted = _execute(
        "DELETE FROM user_actions WHERE user_id = %s AND id = %s",
        (user_id, item_id),
    )
    if deleted <= 0:
        return False
    _store_completed(user_id, BUCKET_ACTIONS, record)
    return True


def mark_goal_completed(username: str, item_id: str) -> bool:
    user_id = _get_user_id(username)
    df = _fetch_dataframe(
        "SELECT id, title, description, status, target_date, created_at FROM user_goals WHERE user_id = %s AND id = %s LIMIT 1",
        (user_id, item_id),
    )
    if df.empty:
        return False
    record = _records(df)[0]
    deleted = _execute(
        "DELETE FROM user_goals WHERE user_id = %s AND id = %s",
        (user_id, item_id),
    )
    if deleted <= 0:
        return False
    _store_completed(user_id, BUCKET_GOALS, record)
    return True


def delete_goal(username: str, item_id: str) -> bool:
    if not item_id:
        return False
    return delete_items(username, [(BUCKET_GOALS, item_id)]) > 0


def update_item(username: str, bucket: str, item_id: str, updates: Dict) -> bool:
    if not updates:
        return False
    user_id = _get_user_id(username)

    if bucket in SUGGESTION_BUCKETS:
        column_map = {
            "title": "title",
            "description": "description",
            "contact": "contact",
            "name": "title",
        }
        values_by_column: Dict[str, Optional[str]] = {}
        for field, column in column_map.items():
            if field not in updates:
                continue
            value = updates[field]
            if value is None:
                continue
            if isinstance(value, str):
                value = value.strip()
            values_by_column[column] = value or None
        if "type" in updates:
            raw_type = updates.get("type")
            cleaned_type = raw_type.strip() if isinstance(raw_type, str) else raw_type
            values_by_column["action_type"] = cleaned_type or None
        if not values_by_column:
            return False
        params = list(values_by_column.values())
        params.extend([user_id, item_id])
        set_clause = ", ".join(f"{column}=%s" for column in values_by_column)
        return (
            _execute(
                f"UPDATE user_suggestions SET {set_clause} WHERE user_id = %s AND id = %s",
                tuple(params),
            )
            > 0
        )

    if bucket == BUCKET_ACTIONS:
        column_map = {
            "title": "title",
            "description": "description",
            "status": "status",
        }
        values_by_column: Dict[str, Optional[str]] = {}
        for field, column in column_map.items():
            if field not in updates:
                continue
            value = updates[field]
            if value is None:
                continue
            if isinstance(value, str):
                value = value.strip()
            values_by_column[column] = value or None
        if not values_by_column:
            return False
        params = list(values_by_column.values())
        params.extend([user_id, item_id])
        set_clause = ", ".join(f"{column}=%s" for column in values_by_column)
        return (
            _execute(
                f"UPDATE user_actions SET {set_clause} WHERE user_id = %s AND id = %s",
                tuple(params),
            )
            > 0
        )

    if bucket == BUCKET_GOALS:
        column_map = {
            "title": "title",
            "description": "description",
            "status": "status",
            "target_date": "target_date",
        }
        values_by_column: Dict[str, Optional[str]] = {}
        for field, column in column_map.items():
            if field not in updates:
                continue
            value = updates[field]
            if value is None:
                continue
            if isinstance(value, str):
                value = value.strip()
            if column == "target_date" and not value:
                value = None
            values_by_column[column] = value
        if not values_by_column:
            return False
        params = list(values_by_column.values())
        params.extend([user_id, item_id])
        set_clause = ", ".join(f"{column}=%s" for column in values_by_column)
        return (
            _execute(
                f"UPDATE user_goals SET {set_clause} WHERE user_id = %s AND id = %s",
                tuple(params),
            )
            > 0
        )

    return False


def delete_items(username: str, targets: List[Tuple[str, str]]) -> int:
    if not targets:
        return 0
    user_id = _get_user_id(username)
    removed = 0
    for bucket, item_id in targets:
        if not item_id:
            continue
        if bucket in SUGGESTION_BUCKETS:
            removed += _execute(
                "DELETE FROM user_suggestions WHERE user_id = %s AND id = %s",
                (user_id, item_id),
            )
        elif bucket == BUCKET_ACTIONS:
            removed += _execute(
                "DELETE FROM user_actions WHERE user_id = %s AND id = %s",
                (user_id, item_id),
            )
        elif bucket == BUCKET_GOALS:
            removed += _execute(
                "DELETE FROM user_goals WHERE user_id = %s AND id = %s",
                (user_id, item_id),
            )
        elif bucket == BUCKET_COMPLETED:
            removed += _execute(
                "DELETE FROM completed_items WHERE user_id = %s AND id = %s",
                (user_id, item_id),
            )
    return removed


def list_user_content(username: str) -> Dict[str, List[Dict]]:
    profile = get_user_profile(username)
    if not profile:
        return {
            BUCKET_RENEWABLE: [],
            BUCKET_COMMUNITIES: [],
            BUCKET_CARBON: [],
            BUCKET_GREENER: [],
            BUCKET_SOLUTIONS: [],
            BUCKET_ACTIONS: [],
            BUCKET_GOALS: [],
            BUCKET_COMPLETED: [],
        }
    suggestions = profile.get("suggestions", {})
    return {
        BUCKET_RENEWABLE: list(suggestions.get(BUCKET_RENEWABLE, [])),
        BUCKET_COMMUNITIES: list(suggestions.get(BUCKET_COMMUNITIES, [])),
        BUCKET_CARBON: list(suggestions.get(BUCKET_CARBON, [])),
        BUCKET_GREENER: list(suggestions.get(BUCKET_GREENER, [])),
        BUCKET_SOLUTIONS: list(suggestions.get(BUCKET_SOLUTIONS, [])),
        BUCKET_ACTIONS: list(profile.get(BUCKET_ACTIONS, [])),
        BUCKET_GOALS: list(profile.get(BUCKET_GOALS, [])),
        BUCKET_COMPLETED: list(profile.get(BUCKET_COMPLETED, [])),
    }


def get_user_stats(username: str) -> Dict[str, int]:
    try:
        user_id = _get_user_id(username)
    except ValueError:
        return {
            "renewable": 0,
            "communities": 0,
            "carbon": 0,
            "greener": 0,
            "solutions": 0,
            "actions": 0,
            "goals": 0,
            "completed": 0,
        }

    stats = {
        "renewable": 0,
        "communities": 0,
        "carbon": 0,
        "greener": 0,
        "solutions": 0,
        "actions": 0,
        "goals": 0,
        "completed": 0,
    }

    # Aggregate suggestion counts with explicit column names so downstream consumers
    # can rely on a consistent schema.
    counts_df = _fetch_dataframe(
        """
        SELECT
            COALESCE(SUM(CASE
                WHEN bucket = %s OR (bucket = %s AND action_type = %s)
                THEN 1 ELSE 0 END), 0) AS renewable,
            COALESCE(SUM(CASE WHEN bucket = %s THEN 1 ELSE 0 END), 0) AS communities,
            COALESCE(SUM(CASE
                WHEN bucket = %s AND (action_type IS NULL OR action_type <> %s)
                THEN 1 ELSE 0 END), 0) AS carbon,
            COALESCE(SUM(CASE WHEN bucket = %s THEN 1 ELSE 0 END), 0) AS greener,
            COALESCE(SUM(CASE WHEN bucket = %s THEN 1 ELSE 0 END), 0) AS solutions
        FROM user_suggestions
        WHERE user_id = %s
        """,
        (
            BUCKET_RENEWABLE,
            BUCKET_CARBON,
            "renewable",
            BUCKET_COMMUNITIES,
            BUCKET_CARBON,
            "renewable",
            BUCKET_GREENER,
            BUCKET_SOLUTIONS,
            user_id,
        ),
    )
    if not counts_df.empty:
        counts = counts_df.iloc[0].to_dict()
        for key in ("renewable", "communities", "carbon", "greener", "solutions"):
            stats[key] = int(counts.get(key) or 0)

    stats["actions"] = int(_fetch_scalar(
        "SELECT COUNT(*) FROM user_actions WHERE user_id = %s",
        (user_id,),
    ) or 0)
    stats["goals"] = int(_fetch_scalar(
        "SELECT COUNT(*) FROM user_goals WHERE user_id = %s",
        (user_id,),
    ) or 0)
    stats["completed"] = int(_fetch_scalar(
        "SELECT COUNT(*) FROM completed_items WHERE user_id = %s",
        (user_id,),
    ) or 0)
    return stats
