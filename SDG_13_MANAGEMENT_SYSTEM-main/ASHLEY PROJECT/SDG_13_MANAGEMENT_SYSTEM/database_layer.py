"""Improved database connection management with connection pooling."""

import mysql.connector
from mysql.connector import Error
import logging
from typing import Optional, Dict, List
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Manages MySQL connections with connection pooling."""
    
    _pool = None
    
    @classmethod
    def initialize(cls, host: str, port: int, user: str, password: str,
                   database: str, pool_size: int = 5) -> None:
        """
        Initialize connection pool.
        
        Args:
            host: Database host
            port: Database port
            user: Database user
            password: Database password
            database: Database name
            pool_size: Maximum connections in pool
        """
        try:
            from mysql.connector import pooling
            cls._pool = pooling.MySQLConnectionPool(
                pool_name="sdg13_pool",
                pool_size=pool_size,
                pool_reset_session=True,
                host=host,
                port=port,
                user=user,
                password=password,
                database=database
            )
            logger.info(f"Connection pool initialized: {pool_size} connections")
        except Error as e:
            logger.error(f"Failed to initialize connection pool: {e}")
            raise
    
    @classmethod
    @contextmanager
    def get_connection(cls):
        """
        Get connection from pool.
        
        Usage:
            with DatabaseConnection.get_connection() as conn:
                cursor = conn.cursor()
                # perform operations
        """
        if cls._pool is None:
            raise RuntimeError("Connection pool not initialized. Call initialize() first.")
        
        conn = None
        try:
            conn = cls._pool.get_connection()
            yield conn
        except Error as e:
            logger.error(f"Database connection error: {e}")
            raise
        finally:
            if conn and conn.is_connected():
                conn.close()


class DatabaseRepository:
    """Base repository for database operations with parameterized queries."""
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def execute(self, query: str, params: tuple = ()) -> int:
        """
        Execute INSERT/UPDATE/DELETE with parameterized query.
        
        Args:
            query: SQL query with %s placeholders
            params: Tuple of parameters
            
        Returns:
            Number of affected rows
        """
        try:
            with DatabaseConnection.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                conn.commit()
                affected = cursor.rowcount
                cursor.close()
                self.logger.debug(f"Query executed, affected rows: {affected}")
                return affected
        except Error as e:
            self.logger.error(f"Database error: {e}")
            raise
    
    def fetch_one(self, query: str, params: tuple = ()) -> Optional[Dict]:
        """Execute SELECT and return single row as dictionary."""
        try:
            with DatabaseConnection.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, params)
                result = cursor.fetchone()
                cursor.close()
                return result
        except Error as e:
            self.logger.error(f"Database error: {e}")
            raise
    
    def fetch_all(self, query: str, params: tuple = ()) -> List[Dict]:
        """Execute SELECT and return all rows as list of dictionaries."""
        try:
            with DatabaseConnection.get_connection() as conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(query, params)
                results = cursor.fetchall()
                cursor.close()
                return results
        except Error as e:
            self.logger.error(f"Database error: {e}")
            raise
    
    def fetch_scalar(self, query: str, params: tuple = ()) -> Optional[int]:
        """Execute SELECT and return single numeric value."""
        try:
            result = self.fetch_one(query, params)
            if result:
                return result[next(iter(result))]
            return None
        except Error as e:
            self.logger.error(f"Database error: {e}")
            raise


class UserRepository(DatabaseRepository):
    """User data access operations."""
    
    def create(self, username: str, email: str, password: str) -> Optional[Dict]:
        """Create new user."""
        query = """
            INSERT INTO users (username, email, password)
            VALUES (%s, %s, %s)
        """
        try:
            self.execute(query, (username, email, password))
            return self.get_by_username(username)
        except Exception as e:
            self.logger.error(f"Failed to create user: {e}")
            raise
    
    def get_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username."""
        query = "SELECT id, username, email, created_at FROM users WHERE username = %s"
        return self.fetch_one(query, (username,))
    
    def get_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email."""
        query = "SELECT * FROM users WHERE email = %s"
        return self.fetch_one(query, (email,))
    
    def get_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID."""
        query = "SELECT id, username, email, created_at FROM users WHERE id = %s"
        return self.fetch_one(query, (user_id,))
    
    def get_password_hash(self, username: str) -> Optional[str]:
        """Get password hash for authentication."""
        query = "SELECT password FROM users WHERE username = %s"
        result = self.fetch_one(query, (username,))
        return result['password'] if result else None
    
    def update(self, user_id: int, **kwargs) -> Optional[Dict]:
        """Update user fields."""
        allowed_fields = {'email', 'password'}
        fields = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not fields:
            return self.get_by_id(user_id)
        
        set_clause = ", ".join(f"{k} = %s" for k in fields.keys())
        values = list(fields.values()) + [user_id]
        query = f"UPDATE users SET {set_clause} WHERE id = %s"
        
        self.execute(query, tuple(values))
        return self.get_by_id(user_id)


class ContentRepository(DatabaseRepository):
    """User content (suggestions, actions, goals) data access."""
    
    def create_suggestion(self, user_id: int, bucket: str, title: str,
                         description: str = None, contact: str = None) -> Dict:
        """Create a new suggestion/idea."""
        query = """
            INSERT INTO user_suggestions 
            (user_id, bucket, title, description, contact)
            VALUES (%s, %s, %s, %s, %s)
        """
        self.execute(query, (user_id, bucket, title, description, contact))
        return {"status": "created", "user_id": user_id, "bucket": bucket}
    
    def get_user_suggestions(self, user_id: int, bucket: str = None) -> List[Dict]:
        """Get user's suggestions, optionally filtered by bucket."""
        if bucket:
            query = "SELECT * FROM user_suggestions WHERE user_id = %s AND bucket = %s"
            return self.fetch_all(query, (user_id, bucket))
        else:
            query = "SELECT * FROM user_suggestions WHERE user_id = %s"
            return self.fetch_all(query, (user_id,))
    
    def delete_suggestion(self, suggestion_id: str) -> int:
        """Delete suggestion by ID."""
        query = "DELETE FROM user_suggestions WHERE id = %s"
        return self.execute(query, (suggestion_id,))
    
    def create_action(self, user_id: int, title: str, description: str = None) -> Dict:
        """Create a new action."""
        query = """
            INSERT INTO user_actions (user_id, title, description, status)
            VALUES (%s, %s, %s, 'pending')
        """
        self.execute(query, (user_id, title, description))
        return {"status": "created", "user_id": user_id}
    
    def get_user_actions(self, user_id: int) -> List[Dict]:
        """Get all user actions."""
        query = "SELECT * FROM user_actions WHERE user_id = %s"
        return self.fetch_all(query, (user_id,))
