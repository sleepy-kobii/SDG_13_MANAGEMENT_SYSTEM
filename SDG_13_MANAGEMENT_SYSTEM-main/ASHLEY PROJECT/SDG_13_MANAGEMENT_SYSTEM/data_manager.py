"""Database manager for SDG 13 Management System.

This module centralizes all interaction with the MySQL database used
by the SDG 13 climate action app.  It is responsible for:

* creating the database and core tables if they do not yet exist,
* registering users and authenticating logins,
* inserting and updating suggestions, actions, goals, and completed
    climate‑related items,
* returning convenient, Python‑friendly structures for the UI layers.
"""

from __future__ import annotations

import datetime as dt
import os
import warnings
from contextlib import contextmanager
from typing import Dict, List, Optional, Tuple, Union

import mysql.connector
from mysql.connector import Error, IntegrityError
import pandas as pd
from pandas import Timestamp

warnings.filterwarnings("ignore", message=".*pandas only supports SQLAlchemy.*")

# Buckets (logical groups of user content stored in tables)
BUCKET_RENEWABLE, BUCKET_COMMUNITIES, BUCKET_CARBON = "renewable_energy", "communities", "carbon_ideas"
BUCKET_GREENER, BUCKET_SOLUTIONS = "greener_planet", "climate_solutions"
BUCKET_ACTIONS, BUCKET_GOALS, BUCKET_COMPLETED = "actions", "goals", "completed"
SUGGESTION_BUCKETS = {BUCKET_RENEWABLE, BUCKET_COMMUNITIES, BUCKET_CARBON, BUCKET_GREENER, BUCKET_SOLUTIONS}
USER_BUCKETS = [*SUGGESTION_BUCKETS, BUCKET_ACTIONS, BUCKET_GOALS, BUCKET_COMPLETED]
CATEGORY_BUCKETS = {"renewable": BUCKET_RENEWABLE, "communities": BUCKET_COMMUNITIES, "carbon": BUCKET_CARBON, "greener": BUCKET_GREENER, "solutions": BUCKET_SOLUTIONS}

# DB Config (can be overridden via environment variables)
DB_HOST, DB_PORT = os.getenv("CLIMATE_DB_HOST", "127.0.0.1"), int(os.getenv("CLIMATE_DB_PORT", "3306"))
DB_USER, DB_PASSWORD, DB_NAME = os.getenv("CLIMATE_DB_USER", "root"), os.getenv("CLIMATE_DB_PASSWORD", ""), "sdg13"
_SCHEMA_READY = False  # Lazy flag so we create tables only once

@contextmanager
def _connection(include_database: bool = True):
    """Context manager that yields a MySQL connection.

    When *include_database* is False we connect only to the server so
    the caller can create the `sdg13` database itself.
    """

    config = {"host": DB_HOST, "port": DB_PORT, "user": DB_USER, "password": DB_PASSWORD}
    if include_database:
        config["database"] = DB_NAME

    conn = mysql.connector.connect(**config)
    try:
        yield conn
    finally:
        conn.close()

def _lazy_init() -> None:
    """Ensure the database schema exists before any operation.

    This function is called at the top of all public DB helpers so the
    rest of the code can assume tables are present.
    """

    global _SCHEMA_READY
    if not _SCHEMA_READY:
        _ensure_schema()
        _SCHEMA_READY = True

def _ensure_schema() -> None:
    """Create the database and tables if they do not already exist."""
    try:
        with _connection(False) as conn:
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` DEFAULT CHARACTER SET utf8mb4")
            conn.commit(); cursor.close()
    except Error as e:
        raise RuntimeError("Unable to connect to MySQL. Verify XAMPP is running.") from e

    # Core tables backing the SDG13 app
    tables = [
        """CREATE TABLE IF NOT EXISTS users (id INT AUTO_INCREMENT PRIMARY KEY, username VARCHAR(64) NOT NULL UNIQUE, 
        password VARCHAR(255) NOT NULL, email VARCHAR(128) NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB""",
        """CREATE TABLE IF NOT EXISTS user_suggestions (id CHAR(32) PRIMARY KEY, user_id INT NOT NULL, bucket VARCHAR(32) NOT NULL, 
        title VARCHAR(255) NOT NULL, description TEXT, contact VARCHAR(120), action_type VARCHAR(32), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE, INDEX(user_id, bucket)) ENGINE=InnoDB""",
        """CREATE TABLE IF NOT EXISTS user_actions (id CHAR(32) PRIMARY KEY, user_id INT NOT NULL, title VARCHAR(255) NOT NULL, 
        description TEXT, status VARCHAR(20) DEFAULT 'pending', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE, INDEX(user_id)) ENGINE=InnoDB""",
        """CREATE TABLE IF NOT EXISTS user_goals (id CHAR(32) PRIMARY KEY, user_id INT NOT NULL, title VARCHAR(255) NOT NULL, 
        description TEXT, status VARCHAR(20) DEFAULT 'active', target_date DATE, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE, INDEX(user_id)) ENGINE=InnoDB""",
        """CREATE TABLE IF NOT EXISTS completed_items (id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL, related_id INT, 
        title VARCHAR(255) NOT NULL, description TEXT, source VARCHAR(32) NOT NULL, status VARCHAR(20), notes TEXT, target_date DATE, 
        completed_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP, created_at TIMESTAMP NULL,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE, INDEX(user_id), INDEX(source)) ENGINE=InnoDB"""
    ]
    # Apply table creation statements and small migrations
    with _connection() as conn:
        cursor = conn.cursor()
        for sql in tables: cursor.execute(sql)
        cursor.execute("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=%s AND table_name='user_suggestions' AND column_name='action_type'", (DB_NAME,))
        if not cursor.fetchone()[0]:
            cursor.execute("ALTER TABLE user_suggestions ADD COLUMN action_type VARCHAR(32) NULL AFTER contact")
        conn.commit(); cursor.close()

def _execute(query: str, params: Tuple = ()):  # -> int
    """Execute INSERT/UPDATE/DELETE and return lastrowid or rowcount."""
    _lazy_init()
    with _connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params); conn.commit()
        result = cursor.lastrowid if query.strip().upper().startswith('INSERT') else cursor.rowcount
        cursor.close()
    return result

def _fetch_dataframe(query: str, params: Tuple = ()) -> pd.DataFrame:
    """Run a SELECT and return the result as a pandas DataFrame."""
    _lazy_init()
    with _connection() as conn:
        return pd.read_sql(query, conn, params=params)

def _fetch_scalar(query: str, params: Tuple = ()) -> int:
    """Run a SELECT that returns a single numeric value (COUNT etc.)."""
    _lazy_init()
    with _connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone(); cursor.close()
    return int(row[0]) if row and row[0] is not None else 0

def _get_user_id(username: str) -> int:
    """Look up the internal numeric ID for a username."""
    df = _fetch_dataframe("SELECT id FROM users WHERE username=%s LIMIT 1", (username,))
    if df.empty: raise ValueError("User not found")
    return int(df.iloc[0]["id"])

def _to_iso(value):
    """Convert datetime / date values to ISO‑8601 strings for the UI."""
    if isinstance(value, (Timestamp, dt.datetime)): return value if isinstance(value, Timestamp) else value.isoformat()
    return value.isoformat() if isinstance(value, dt.date) else value

def _records(df: pd.DataFrame) -> List[Dict]:
    """Convert dataframe rows to dicts, normalising date fields to ISO."""
    rows = df.to_dict(orient="records")
    for row in rows:
        for k, v in list(row.items()): row[k] = _to_iso(v)
    return rows

def register_user(username: str, password: str, email: str) -> None:
    """Register a new user account.

    Raises a ValueError if a required field is empty or if the username
    already exists in the database.
    """
    if not all([username, password, email]): raise ValueError("All fields required")
    try:
        _execute("INSERT INTO users (username, password, email) VALUES (%s,%s,%s)", (username.strip(), password, email.strip()))
    except IntegrityError as e:
        raise ValueError("Username already exists") from e

def authenticate_user(username: str, password: str) -> bool:
    """Return True when the username/password combination is valid."""
    df = _fetch_dataframe("SELECT password FROM users WHERE username=%s LIMIT 1", (username,))
    return not df.empty and df.iloc[0]["password"] == password

def get_user_profile(username: str) -> Optional[Dict]:
    """Return full profile data plus all user content buckets.

    The result is shaped specifically for the GUI code so that each
    bucket key (suggestions, actions, goals, completed) contains a list
    of plain dictionaries.
    """
    user_df = _fetch_dataframe("SELECT id, username, password, email, created_at FROM users WHERE username=%s LIMIT 1", (username,))
    if user_df.empty: return None
    user_row = user_df.to_dict(orient="records")[0]
    user_id = int(user_row["id"])
    profile = {"password": user_row["password"], "email": user_row["email"], "created_at": _to_iso(user_row.get("created_at")),
               "suggestions": {b: [] for b in SUGGESTION_BUCKETS}, BUCKET_ACTIONS: [], BUCKET_GOALS: [], BUCKET_COMPLETED: []}
    
    for record in _records(_fetch_dataframe("SELECT id, bucket, title, description, contact, action_type, created_at FROM user_suggestions WHERE user_id=%s ORDER BY created_at DESC", (user_id,))):
        bucket = record.pop("bucket")
        record["type"] = record.pop("action_type", None) or bucket
        record["description"] = record.get("description", "") or ""
        record["contact"] = record.get("contact", "") or ""
        if bucket == BUCKET_COMMUNITIES: record.setdefault("name", record.get("title", ""))
        profile["suggestions"].setdefault(bucket, []).append(record)
    
    profile[BUCKET_ACTIONS] = _records(_fetch_dataframe("SELECT id, title, description, status, created_at FROM user_actions WHERE user_id=%s ORDER BY created_at DESC", (user_id,)))
    profile[BUCKET_GOALS] = _records(_fetch_dataframe("SELECT id, title, description, status, target_date, created_at FROM user_goals WHERE user_id=%s ORDER BY created_at DESC", (user_id,)))
    profile[BUCKET_COMPLETED] = _records(_fetch_dataframe("SELECT id, related_id, title, description, source, status, notes, target_date, completed_on, created_at FROM completed_items WHERE user_id=%s ORDER BY completed_on DESC", (user_id,)))
    return profile

def update_user_email(username: str, email: str) -> None:
    """Update a user's e‑mail address."""
    _execute("UPDATE users SET email=%s WHERE id=%s", (email.strip(), _get_user_id(username)))

def add_category_idea(
    username: str,
    bucket: str,
    title: str,
    description: str,
    *,
    contact: str = "",
    type: str = "",
):
    """Generic helper for inserting an idea into any suggestion bucket."""
    if bucket not in SUGGESTION_BUCKETS: raise ValueError("Unsupported category")
    user_id = _get_user_id(username)
    entry_id = _execute("INSERT INTO user_suggestions (user_id, bucket, title, description, contact, action_type) VALUES (%s,%s,%s,%s,%s,%s)",
                        (user_id, bucket, title.strip(), description.strip() or None, contact.strip() or None, type.strip() or None))
    entry = {"id": entry_id, "title": title.strip(), "description": description.strip(), "contact": contact.strip(), 
             "type": type.strip() or bucket, "created_at": dt.datetime.utcnow().isoformat()}
    if bucket == BUCKET_COMMUNITIES: entry["name"] = title.strip()
    return entry

def add_renewable_suggestion(username: str, title: str, description: str):
    """Shortcut for adding an idea in the renewable bucket."""
    return add_category_idea(username, BUCKET_RENEWABLE, title, description)

def add_renewable_idea(username: str, title: str, description: str):
    """Alias kept for backwards compatibility in the UI code."""
    return add_renewable_suggestion(username, title, description)

def add_community_group(username: str, name: str, contact: str, description: str):
    """Insert a new community group suggestion with contact details."""
    return add_category_idea(username, BUCKET_COMMUNITIES, name, description, contact=contact)

def list_all_communities(current_username: str) -> list:
    """List all community groups from all users with ownership info."""
    try:
        current_user_id = _get_user_id(current_username)
    except ValueError:
        current_user_id = -1
    
    df = _fetch_dataframe("""
        SELECT s.id, s.user_id, s.title, s.description, s.contact, s.created_at, u.username as owner
        FROM user_suggestions s
        JOIN users u ON s.user_id = u.id
        WHERE s.bucket = %s
        ORDER BY s.created_at DESC
    """, (BUCKET_COMMUNITIES,))
    
    results = []
    for record in _records(df):
        record["name"] = record.get("title", "")
        record["is_owner"] = (record.get("user_id") == current_user_id)
        record["owner"] = record.get("owner", "Unknown")
        results.append(record)
    return results

def delete_community_group(username: str, group_id: int) -> bool:
    """Delete a community group only if the user owns it."""
    user_id = _get_user_id(username)
    result = _fetch_dataframe("SELECT user_id FROM user_suggestions WHERE id=%s AND bucket=%s", (group_id, BUCKET_COMMUNITIES))
    if result.empty:
        return False
    owner_id = int(result.iloc[0]["user_id"])
    if owner_id != user_id:
        raise PermissionError("You can only delete your own community groups.")
    _execute("DELETE FROM user_suggestions WHERE id=%s AND user_id=%s AND bucket=%s", (group_id, user_id, BUCKET_COMMUNITIES))
    return True

def add_action_plan(username: str, title: str, description: str):
    """Insert a new action plan record for the user."""
    user_id = _get_user_id(username)
    entry_id = _execute("INSERT INTO user_actions (user_id, title, description) VALUES (%s,%s,%s)", (user_id, title.strip(), description.strip() or None))
    return {"id": entry_id, "title": title.strip(), "description": description.strip(), "status": "pending", "created_at": dt.datetime.utcnow().isoformat()}

def add_goal(username: str, title: str, description: str, target_date: Optional[str] = None):
    """Insert a new goal with an optional target completion date."""
    user_id = _get_user_id(username)
    entry_id = _execute("INSERT INTO user_goals (user_id, title, description, target_date) VALUES (%s,%s,%s,%s)", 
                        (user_id, title.strip(), description.strip() or None, target_date.strip() if target_date else None))
    return {"id": entry_id, "title": title.strip(), "description": description.strip(), "status": "active", 
            "target_date": target_date.strip() if target_date else "", "created_at": dt.datetime.utcnow().isoformat()}

def _store_completed(user_id: int, source: str, item: Dict) -> None:
    """Internal helper to copy an item into the completed_items table."""
    created_at = item.get("created_at")
    if created_at and isinstance(created_at, str):
        try: created_at = created_at.replace('T', ' ').split('.')[0]
        except: created_at = None
    _execute("INSERT INTO completed_items (user_id, related_id, title, description, source, status, notes, target_date, created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
             (user_id, item.get("id"), item.get("title", ""), item.get("description", ""), source, item.get("status") or None, 
              item.get("notes") or None, item.get("target_date") or None, created_at or None))

def mark_action_completed(username: str, item_id: Union[int, str]) -> bool:
    """Move a pending action into the completed bucket.

    Returns True if the action existed and was moved, False otherwise.
    """
    user_id = _get_user_id(username)
    item_id = int(item_id) if isinstance(item_id, str) else item_id
    df = _fetch_dataframe("SELECT id, title, description, status, created_at FROM user_actions WHERE user_id=%s AND id=%s LIMIT 1", (user_id, item_id))
    if df.empty: return False
    if _execute("DELETE FROM user_actions WHERE user_id=%s AND id=%s", (user_id, item_id)) <= 0: return False
    _store_completed(user_id, BUCKET_ACTIONS, _records(df)[0])
    return True

def mark_goal_completed(username: str, item_id: Union[int, str]) -> bool:
    """Move an active goal into the completed bucket."""
    user_id = _get_user_id(username)
    item_id = int(item_id) if isinstance(item_id, str) else item_id
    df = _fetch_dataframe("SELECT id, title, description, status, target_date, created_at FROM user_goals WHERE user_id=%s AND id=%s LIMIT 1", (user_id, item_id))
    if df.empty: return False
    if _execute("DELETE FROM user_goals WHERE user_id=%s AND id=%s", (user_id, item_id)) <= 0: return False
    _store_completed(user_id, BUCKET_GOALS, _records(df)[0])
    return True

def delete_goal(username: str, item_id: Union[int, str]) -> bool:
    """Convenience wrapper for deleting a goal by ID."""
    return False if not item_id else delete_items(username, [(BUCKET_GOALS, item_id)]) > 0

def update_item(username: str, bucket: str, item_id: Union[int, str], updates: Dict) -> bool:
    """Update a record in any supported bucket.

    *username* and *bucket* identify the logical row, *updates* carries
    only the fields that should be changed.
    """
    if not updates: return False
    user_id, item_id = _get_user_id(username), int(item_id) if isinstance(item_id, str) else item_id
    
    if bucket in SUGGESTION_BUCKETS:
        vals = {}
        for field, col in {"title": "title", "description": "description", "contact": "contact", "name": "title"}.items():
            if field in updates and updates[field] is not None:
                v = updates[field].strip() if isinstance(updates[field], str) else updates[field]
                vals[col] = v or None
        if "type" in updates: vals["action_type"] = updates["type"].strip() if isinstance(updates.get("type"), str) else updates.get("type") or None
        if not vals: return False
        set_clause = ", ".join(f"{c}=%s" for c in vals)
        return _execute(f"UPDATE user_suggestions SET {set_clause} WHERE user_id=%s AND id=%s", (*vals.values(), user_id, item_id)) > 0
    
    if bucket == BUCKET_ACTIONS:
        vals = {}
        for field, col in {"title": "title", "description": "description", "status": "status"}.items():
            if field in updates and updates[field] is not None:
                vals[col] = updates[field].strip() if isinstance(updates[field], str) else updates[field] or None
        if not vals: return False
        return _execute(f"UPDATE user_actions SET {', '.join(f'{c}=%s' for c in vals)} WHERE user_id=%s AND id=%s", (*vals.values(), user_id, item_id)) > 0
    
    if bucket == BUCKET_GOALS:
        vals = {}
        for field, col in {"title": "title", "description": "description", "status": "status", "target_date": "target_date"}.items():
            if field in updates and updates[field] is not None:
                v = updates[field].strip() if isinstance(updates[field], str) else updates[field]
                vals[col] = None if col == "target_date" and not v else v
        if not vals: return False
        return _execute(f"UPDATE user_goals SET {', '.join(f'{c}=%s' for c in vals)} WHERE user_id=%s AND id=%s", (*vals.values(), user_id, item_id)) > 0
    return False

def delete_items(username: str, targets: List[Tuple[str, Union[int, str]]]) -> int:
    """Delete one or more items from various buckets.

    Returns the number of rows removed.
    """
    if not targets: return 0
    user_id, removed = _get_user_id(username), 0
    for bucket, item_id in targets:
        if not item_id: continue
        item_id = int(item_id) if isinstance(item_id, str) else item_id
        if bucket in SUGGESTION_BUCKETS: removed += _execute("DELETE FROM user_suggestions WHERE user_id=%s AND id=%s", (user_id, item_id))
        elif bucket == BUCKET_ACTIONS: removed += _execute("DELETE FROM user_actions WHERE user_id=%s AND id=%s", (user_id, item_id))
        elif bucket == BUCKET_GOALS: removed += _execute("DELETE FROM user_goals WHERE user_id=%s AND id=%s", (user_id, item_id))
        elif bucket == BUCKET_COMPLETED: removed += _execute("DELETE FROM completed_items WHERE user_id=%s AND id=%s", (user_id, item_id))
    return removed

def list_user_content(username: str) -> Dict[str, List[Dict]]:
    """Return a mapping of bucket name -> list of user items."""
    profile = get_user_profile(username)
    if not profile: return {b: [] for b in [*SUGGESTION_BUCKETS, BUCKET_ACTIONS, BUCKET_GOALS, BUCKET_COMPLETED]}
    sugg = profile.get("suggestions", {})
    return {BUCKET_RENEWABLE: list(sugg.get(BUCKET_RENEWABLE, [])), BUCKET_COMMUNITIES: list(sugg.get(BUCKET_COMMUNITIES, [])),
            BUCKET_CARBON: list(sugg.get(BUCKET_CARBON, [])), BUCKET_GREENER: list(sugg.get(BUCKET_GREENER, [])),
            BUCKET_SOLUTIONS: list(sugg.get(BUCKET_SOLUTIONS, [])), BUCKET_ACTIONS: list(profile.get(BUCKET_ACTIONS, [])),
            BUCKET_GOALS: list(profile.get(BUCKET_GOALS, [])), BUCKET_COMPLETED: list(profile.get(BUCKET_COMPLETED, []))}

def get_user_stats(username: str) -> Dict[str, int]:
    """Return counts for each category used in the Home screen cards."""
    try: user_id = _get_user_id(username)
    except ValueError: return {k: 0 for k in ["renewable", "communities", "carbon", "greener", "solutions", "actions", "goals", "completed"]}
    
    stats = {k: 0 for k in ["renewable", "communities", "carbon", "greener", "solutions", "actions", "goals", "completed"]}
    counts_df = _fetch_dataframe("""SELECT COALESCE(SUM(CASE WHEN bucket=%s OR (bucket=%s AND action_type=%s) THEN 1 ELSE 0 END), 0) AS renewable,
        COALESCE(SUM(CASE WHEN bucket=%s THEN 1 ELSE 0 END), 0) AS communities,
        COALESCE(SUM(CASE WHEN bucket=%s AND (action_type IS NULL OR action_type<>%s) THEN 1 ELSE 0 END), 0) AS carbon,
        COALESCE(SUM(CASE WHEN bucket=%s THEN 1 ELSE 0 END), 0) AS greener,
        COALESCE(SUM(CASE WHEN bucket=%s THEN 1 ELSE 0 END), 0) AS solutions FROM user_suggestions WHERE user_id=%s""",
        (BUCKET_RENEWABLE, BUCKET_CARBON, "renewable", BUCKET_COMMUNITIES, BUCKET_CARBON, "renewable", BUCKET_GREENER, BUCKET_SOLUTIONS, user_id))
    if not counts_df.empty:
        for k in ["renewable", "communities", "carbon", "greener", "solutions"]:
            stats[k] = int(counts_df.iloc[0].get(k) or 0)
    stats["actions"] = _fetch_scalar("SELECT COUNT(*) FROM user_actions WHERE user_id=%s", (user_id,))
    stats["goals"] = _fetch_scalar("SELECT COUNT(*) FROM user_goals WHERE user_id=%s", (user_id,))
    stats["completed"] = _fetch_scalar("SELECT COUNT(*) FROM completed_items WHERE user_id=%s", (user_id,))
    return stats
