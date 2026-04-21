# SDG 13 Management System - Enterprise Improvement Plan

## Executive Summary
This document provides a comprehensive analysis of your current Python system with actionable improvements for security, scalability, and maintainability. All recommendations use **only Python** libraries and can be implemented incrementally.

---

## 1. CURRENT ISSUES & ANALYSIS

### 1.1 Architecture Issues
- **Monolithic structure**: UI logic tightly coupled with database operations
- **Repeated code patterns**: Subprocess launching in multiple files
- **No clear separation of concerns**: Database, business logic, and UI in same modules
- **Desktop-only**: Hard to scale to multi-user server environment

### 1.2 Security Issues
```
❌ CRITICAL:
- Passwords stored in plaintext (no hashing)
- Potential SQL injection (some queries use string formatting)
- Database credentials hardcoded or only in env variables
- No input validation/sanitization
- No rate limiting on authentication
- No session management beyond subprocess arguments

⚠ HIGH:
- No CSRF protection (desktop app, less critical)
- No audit logging of user actions
- Empty password field in DB_CONFIG works by default
- Sensitive data logged to console
```

### 1.3 Database Issues
```
- Schema uses string IDs (CHAR(32)) inconsistently with int auto-increment
- No database migrations system
- Inconsistent naming: "username" vs "user_id", "bucket" vs "category"
- Missing indexes on common queries
- No constraints on status enum values
- Pandas used just for easy DataFrame API (overhead)
```

### 1.4 Code Quality Issues
```
- No logging framework (relies on print/messagebox)
- Weak error messages without context
- No centralized configuration
- Subprocess calls scattered throughout codebase
- Type hints partially used
- No testing infrastructure
```

### 1.5 Performance Issues
```
- DataFrame conversion for single values wastes resources
- No connection pooling (creates new connection per query)
- Missing indexes slow down common queries
- Multiple file writes/reads for asset loading
```

---

## 2. IMPROVED PYTHON PROJECT STRUCTURE

### 2.1 Proposed Directory Layout
```
sdg13_system/
├── config/
│   ├── __init__.py
│   ├── settings.py           # Configuration management
│   ├── constants.py          # App constants
│   └── database.py           # Database config
├── core/
│   ├── __init__.py
│   ├── auth.py               # Authentication logic
│   ├── security.py           # Password hashing, validation
│   └── exceptions.py         # Custom exceptions
├── database/
│   ├── __init__.py
│   ├── connection.py         # DB connection pool
│   ├── models.py             # Data models (OOP)
│   ├── repositories.py       # Data access layer (DAO pattern)
│   └── migrations.py         # Database schema migrations
├── services/
│   ├── __init__.py
│   ├── user_service.py       # User business logic
│   ├── content_service.py    # Content management logic
│   └── goal_service.py       # Goal management logic
├── utils/
│   ├── __init__.py
│   ├── logger.py             # Logging configuration
│   ├── validators.py         # Input validation
│   └── formatters.py         # Data formatting
├── ui/
│   ├── __init__.py
│   ├── base_window.py        # Base class for all windows
│   ├── auth_ui/
│   │   ├── __init__.py
│   │   ├── login.py
│   │   ├── signup.py
│   │   └── signin.py
│   ├── main_ui/
│   │   ├── __init__.py
│   │   ├── home.py
│   │   ├── dashboard.py
│   │   ├── profile.py
│   │   └── ... (other screens)
│   └── components/
│       ├── __init__.py
│       ├── buttons.py        # Reusable button components
│       ├── forms.py          # Reusable form fields
│       └── cards.py          # Reusable card containers
├── tests/
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_database.py
│   ├── test_validators.py
│   └── fixtures.py
├── migrations/               # SQL migration files
│   └── 001_initial_schema.sql
├── .env.example              # Example environment file
├── requirements.txt          # Python dependencies
├── main.py                   # Application entry point
└── README.md                 # Documentation
```

---

## 3. REFACTORED CODE EXAMPLES

### 3.1 Configuration Management (`config/settings.py`)
```python
"""Centralized configuration management for the SDG 13 system."""

import os
from pathlib import Path
from typing import Optional
import logging

class Config:
    """Base configuration class."""
    
    # Application Settings
    APP_NAME = "SDG 13 Management System"
    APP_VERSION = "1.0.0"
    DEBUG = False
    
    # Database Configuration
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "sdg13"
    DB_POOL_SIZE: int = 5
    
    # Security Configuration
    PASSWORD_MIN_LENGTH: int = 8
    PASSWORD_REQUIRE_UPPERCASE: bool = True
    PASSWORD_REQUIRE_NUMBERS: bool = True
    PASSWORD_REQUIRE_SPECIAL: bool = True
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = None
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        config = cls()
        config.DB_HOST = os.getenv("CLIMATE_DB_HOST", config.DB_HOST)
        config.DB_PORT = int(os.getenv("CLIMATE_DB_PORT", config.DB_PORT))
        config.DB_USER = os.getenv("CLIMATE_DB_USER", config.DB_USER)
        config.DB_PASSWORD = os.getenv("CLIMATE_DB_PASSWORD", config.DB_PASSWORD)
        config.DEBUG = os.getenv("CLIMATE_DEBUG", "false").lower() == "true"
        config.LOG_LEVEL = os.getenv("CLIMATE_LOG_LEVEL", config.LOG_LEVEL)
        return config


class DevelopmentConfig(Config):
    """Development environment configuration."""
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    LOG_FILE = "logs/development.log"


class ProductionConfig(Config):
    """Production environment configuration."""
    DEBUG = False
    LOG_LEVEL = "INFO"
    LOG_FILE = "logs/production.log"
    PASSWORD_REQUIRE_UPPERCASE = True
    PASSWORD_REQUIRE_NUMBERS = True
    PASSWORD_REQUIRE_SPECIAL = True


# Load configuration based on environment
ENVIRONMENT = os.getenv("CLIMATE_ENV", "development").lower()
if ENVIRONMENT == "production":
    config = ProductionConfig.from_env()
else:
    config = DevelopmentConfig.from_env()
```

### 3.2 Security Module (`core/security.py`)
```python
"""Security utilities: password hashing, validation, and encryption."""

import re
import bcrypt
from typing import Tuple

class PasswordValidator:
    """Validate passwords against security requirements."""
    
    def __init__(self, min_length: int = 8, require_uppercase: bool = True,
                 require_numbers: bool = True, require_special: bool = True):
        self.min_length = min_length
        self.require_uppercase = require_uppercase
        self.require_numbers = require_numbers
        self.require_special = require_special
    
    def validate(self, password: str) -> Tuple[bool, str]:
        """
        Validate password against requirements.
        
        Returns:
            (is_valid: bool, error_message: str)
        """
        if len(password) < self.min_length:
            return False, f"Password must be at least {self.min_length} characters"
        
        if self.require_uppercase and not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        
        if self.require_numbers and not re.search(r'\d', password):
            return False, "Password must contain at least one number"
        
        if self.require_special and not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain at least one special character"
        
        return True, ""


class PasswordHasher:
    """Securely hash and verify passwords using bcrypt."""
    
    ROUNDS = 12  # Cost factor for bcrypt
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash password using bcrypt.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password (can be stored in database)
        """
        salt = bcrypt.gensalt(rounds=PasswordHasher.ROUNDS)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """
        Verify password against hash.
        
        Args:
            password: Plain text password to verify
            hashed: Hash stored in database
            
        Returns:
            True if password matches hash
        """
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
        except (ValueError, TypeError):
            return False


class InputValidator:
    """Validate and sanitize user input."""
    
    @staticmethod
    def is_valid_username(username: str) -> Tuple[bool, str]:
        """Validate username format."""
        if not 3 <= len(username) <= 64:
            return False, "Username must be 3-64 characters"
        if not re.match(r'^[a-zA-Z0-9_-]+$', username):
            return False, "Username can only contain letters, numbers, hyphens, and underscores"
        return True, ""
    
    @staticmethod
    def is_valid_email(email: str) -> Tuple[bool, str]:
        """Validate email format."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email) or len(email) > 128:
            return False, "Invalid email format"
        return True, ""
    
    @staticmethod
    def sanitize_text(text: str, max_length: int = 500) -> str:
        """
        Sanitize text input.
        - Strip whitespace
        - Remove null bytes
        - Limit length
        """
        text = text.strip() if text else ""
        text = text.replace('\0', '')  # Remove null bytes
        return text[:max_length]
    
    @staticmethod
    def sanitize_title(title: str) -> str:
        """Sanitize title input (stricter than general text)."""
        return InputValidator.sanitize_text(title, max_length=255)
```

### 3.3 Database Connection Pool (`database/connection.py`)
```python
"""Database connection management with connection pooling."""

import mysql.connector
from mysql.connector import Error, pooling
import logging
from typing import Optional
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Manages MySQL connections with pooling."""
    
    _pool: Optional[pooling.MySQLConnectionPool] = None
    
    @classmethod
    def initialize(cls, config: dict, pool_name: str = "sdg13_pool",
                   pool_size: int = 5) -> None:
        """
        Initialize connection pool.
        
        Args:
            config: Database configuration dictionary
            pool_name: Name for the connection pool
            pool_size: Maximum connections in pool
        """
        try:
            cls._pool = pooling.MySQLConnectionPool(
                pool_name=pool_name,
                pool_size=pool_size,
                pool_reset_session=True,
                **config
            )
            logger.info(f"Connection pool initialized: {pool_name}")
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
            self.logger.error(f"Database error: {e}, Query: {query}")
            raise
    
    def fetch_one(self, query: str, params: tuple = ()) -> Optional[dict]:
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
    
    def fetch_all(self, query: str, params: tuple = ()) -> list:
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
        result = self.fetch_one(query, params)
        return result[next(iter(result))] if result else None
```

### 3.4 User Service (`services/user_service.py`)
```python
"""Business logic for user management."""

import logging
from typing import Optional, Dict
from core.security import PasswordHasher, PasswordValidator, InputValidator
from core.exceptions import ValidationError, UserNotFoundError
from database.repositories import UserRepository
from config.settings import config

logger = logging.getLogger(__name__)


class UserService:
    """High-level user management operations."""
    
    def __init__(self):
        self.user_repo = UserRepository()
        self.password_hasher = PasswordHasher()
        self.password_validator = PasswordValidator(
            min_length=config.PASSWORD_MIN_LENGTH,
            require_uppercase=config.PASSWORD_REQUIRE_UPPERCASE,
            require_numbers=config.PASSWORD_REQUIRE_NUMBERS,
            require_special=config.PASSWORD_REQUIRE_SPECIAL
        )
        self.input_validator = InputValidator()
    
    def register_user(self, username: str, email: str, password: str) -> Dict:
        """
        Register a new user with validation.
        
        Args:
            username: Desired username
            email: User email
            password: User password (will be hashed)
            
        Returns:
            New user data
            
        Raises:
            ValidationError: If input is invalid
            IntegrityError: If username/email already exists
        """
        # Validate inputs
        is_valid, msg = self.input_validator.is_valid_username(username)
        if not is_valid:
            raise ValidationError(f"Invalid username: {msg}")
        
        is_valid, msg = self.input_validator.is_valid_email(email)
        if not is_valid:
            raise ValidationError(f"Invalid email: {msg}")
        
        is_valid, msg = self.password_validator.validate(password)
        if not is_valid:
            raise ValidationError(f"Invalid password: {msg}")
        
        # Check if user exists
        if self.user_repo.get_by_username(username):
            raise ValidationError("Username already exists")
        
        if self.user_repo.get_by_email(email):
            raise ValidationError("Email already registered")
        
        # Hash password and create user
        hashed_password = self.password_hasher.hash_password(password)
        user = self.user_repo.create(
            username=username,
            email=email,
            password=hashed_password
        )
        
        logger.info(f"User registered: {username}")
        return user
    
    def authenticate_user(self, username: str, password: str) -> Dict:
        """
        Authenticate user by username and password.
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            User data if authenticated
            
        Raises:
            UserNotFoundError: If user not found
            ValidationError: If password incorrect
        """
        user = self.user_repo.get_by_username(username)
        if not user:
            logger.warning(f"Login attempt for non-existent user: {username}")
            raise UserNotFoundError(f"User '{username}' not found")
        
        if not self.password_hasher.verify_password(password, user['password']):
            logger.warning(f"Failed login attempt for user: {username}")
            raise ValidationError("Incorrect password")
        
        logger.info(f"User authenticated: {username}")
        return {k: v for k, v in user.items() if k != 'password'}
    
    def update_email(self, username: str, new_email: str) -> Dict:
        """Update user's email address."""
        is_valid, msg = self.input_validator.is_valid_email(new_email)
        if not is_valid:
            raise ValidationError(f"Invalid email: {msg}")
        
        user = self.user_repo.get_by_username(username)
        if not user:
            raise UserNotFoundError(f"User '{username}' not found")
        
        updated_user = self.user_repo.update(user['id'], email=new_email)
        logger.info(f"Email updated for user: {username}")
        return updated_user
    
    def get_user_profile(self, username: str) -> Dict:
        """Get user profile information."""
        user = self.user_repo.get_by_username(username)
        if not user:
            raise UserNotFoundError(f"User '{username}' not found")
        
        return {
            'username': user['username'],
            'email': user['email'],
            'created_at': user['created_at']
        }
```

### 3.5 Logging Configuration (`utils/logger.py`)
```python
"""Centralized logging configuration."""

import logging
import logging.handlers
from pathlib import Path
from config.settings import config


def setup_logging() -> logging.Logger:
    """Configure application logging."""
    
    # Create logs directory if needed
    if config.LOG_FILE:
        log_path = Path(config.LOG_FILE)
        log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, config.LOG_LEVEL))
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Formatter
    formatter = logging.Formatter(config.LOG_FORMAT)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, config.LOG_LEVEL))
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # File handler (if configured)
    if config.LOG_FILE:
        file_handler = logging.handlers.RotatingFileHandler(
            config.LOG_FILE,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(getattr(logging, config.LOG_LEVEL))
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    return root_logger


# Initialize on import
logger = setup_logging()
```

### 3.6 Custom Exceptions (`core/exceptions.py`)
```python
"""Custom exception classes for the application."""


class SDG13Exception(Exception):
    """Base exception for SDG 13 system."""
    pass


class ValidationError(SDG13Exception):
    """Raised when input validation fails."""
    pass


class UserNotFoundError(SDG13Exception):
    """Raised when user is not found."""
    pass


class AuthenticationError(SDG13Exception):
    """Raised when authentication fails."""
    pass


class DatabaseError(SDG13Exception):
    """Raised when database operation fails."""
    pass


class ContentNotFoundError(SDG13Exception):
    """Raised when content is not found."""
    pass
```

### 3.7 Data Models (using dataclasses - `database/models.py`)
```python
"""Data models for the application."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    """User model."""
    id: int
    username: str
    email: str
    created_at: datetime
    password: str = None  # Not included in serialization


@dataclass
class UserAction:
    """User action/goal model."""
    id: str
    user_id: int
    title: str
    description: Optional[str] = None
    status: str = "pending"
    created_at: Optional[datetime] = None


@dataclass
class UserSuggestion:
    """User suggestion/idea model."""
    id: str
    user_id: int
    bucket: str
    title: str
    description: Optional[str] = None
    contact: Optional[str] = None
    action_type: Optional[str] = None
    created_at: Optional[datetime] = None


@dataclass
class Goal:
    """User goal model."""
    id: str
    user_id: int
    title: str
    description: Optional[str] = None
    status: str = "active"
    target_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
```

### 3.8 Improved Database Repository (`database/repositories.py`)
```python
"""Data access layer using repository pattern."""

from typing import Optional, List, Dict
from database.connection import DatabaseRepository
from core.exceptions import DatabaseError


class UserRepository(DatabaseRepository):
    """User data access operations."""
    
    def create(self, username: str, email: str, password: str) -> Dict:
        """Create new user."""
        query = """
            INSERT INTO users (username, email, password)
            VALUES (%s, %s, %s)
        """
        try:
            self.execute(query, (username, email, password))
            return self.get_by_username(username)
        except Exception as e:
            raise DatabaseError(f"Failed to create user: {e}")
    
    def get_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username."""
        query = "SELECT * FROM users WHERE username = %s"
        return self.fetch_one(query, (username,))
    
    def get_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email."""
        query = "SELECT * FROM users WHERE email = %s"
        return self.fetch_one(query, (email,))
    
    def get_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID."""
        query = "SELECT * FROM users WHERE id = %s"
        return self.fetch_one(query, (user_id,))
    
    def update(self, user_id: int, **kwargs) -> Dict:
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
                         description: str, contact: str = None) -> Dict:
        """Create a new suggestion/idea."""
        query = """
            INSERT INTO user_suggestions 
            (user_id, bucket, title, description, contact)
            VALUES (%s, %s, %s, %s, %s)
        """
        self.execute(query, (user_id, bucket, title, description, contact))
        return {"status": "created", "user_id": user_id}
    
    def get_user_suggestions(self, user_id: int, bucket: str = None) -> List[Dict]:
        """Get user's suggestions, optionally filtered by bucket."""
        if bucket:
            query = "SELECT * FROM user_suggestions WHERE user_id = %s AND bucket = %s"
            return self.fetch_all(query, (user_id, bucket))
        else:
            query = "SELECT * FROM user_suggestions WHERE user_id = %s"
            return self.fetch_all(query, (user_id,))
    
    def delete_content(self, content_id: str) -> int:
        """Delete content by ID."""
        # Implementation checks which table contains the ID
        # and deletes from appropriate table
        query = "DELETE FROM user_suggestions WHERE id = %s"
        return self.execute(query, (content_id,))
```

---

## 4. SECURITY IMPROVEMENTS

### 4.1 Checklist
- ✅ Password hashing with bcrypt (12 rounds)
- ✅ Input validation for username, email, password
- ✅ Parameterized queries (eliminate SQL injection)
- ✅ Configuration via environment variables
- ✅ Logging of security events
- ✅ No sensitive data in logs
- ✅ Database constraints and validation
- ✅ Rate limiting hooks (optional add-on)
- ✅ Session management (store username securely)

### 4.2 Required Environment Variables
```bash
# .env file
CLIMATE_ENV=development
CLIMATE_DEBUG=false

# Database
CLIMATE_DB_HOST=127.0.0.1
CLIMATE_DB_PORT=3306
CLIMATE_DB_USER=root
CLIMATE_DB_PASSWORD=your_secure_password

# Logging
CLIMATE_LOG_LEVEL=INFO
```

### 4.3 Security Best Practices
1. **Never log passwords** - Only log successful/failed attempts
2. **Use environment variables** - Never hardcode secrets
3. **Validate all inputs** - On both client and server side
4. **Use parameterized queries** - Prevent SQL injection
5. **Hash passwords** - Use bcrypt, never plaintext
6. **Handle errors gracefully** - Don't leak system info

---

## 5. DATABASE IMPROVEMENTS

### 5.1 Improved Schema Design
```sql
-- Enhanced users table with constraints
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL COMMENT 'Bcrypt hashed password',
    email VARCHAR(128) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Content tables with better structure
CREATE TABLE suggestions (
    id CHAR(32) PRIMARY KEY COMMENT 'UUID v4',
    user_id INT NOT NULL,
    category VARCHAR(32) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    contact VARCHAR(120),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_category (category),
    INDEX idx_created_at (created_at),
    CONSTRAINT chk_category CHECK (category IN ('renewable', 'communities', 'carbon', 'greener', 'solutions'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE actions (
    id CHAR(32) PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    CONSTRAINT chk_status CHECK (status IN ('pending', 'in_progress', 'completed', 'cancelled'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Audit log table
CREATE TABLE audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(255) NOT NULL,
    entity_type VARCHAR(50),
    entity_id VARCHAR(255),
    details JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_action (action),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 5.2 Database Migrations System
```python
# database/migrations.py
"""Simple database migration management."""

from pathlib import Path
from database.connection import DatabaseConnection


class MigrationManager:
    """Manage and apply database migrations."""
    
    def __init__(self, migrations_dir: str = "migrations"):
        self.migrations_dir = Path(migrations_dir)
    
    def get_applied_migrations(self) -> set:
        """Get list of already applied migrations."""
        with DatabaseConnection.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS migrations (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    migration_name VARCHAR(255) NOT NULL UNIQUE,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("SELECT migration_name FROM migrations")
            applied = {row[0] for row in cursor.fetchall()}
            cursor.close()
        return applied
    
    def apply_migration(self, migration_file: str) -> bool:
        """Apply a single migration file."""
        migration_path = self.migrations_dir / migration_file
        
        if not migration_path.exists():
            return False
        
        with open(migration_path, 'r') as f:
            sql = f.read()
        
        try:
            with DatabaseConnection.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(sql)
                cursor.execute(
                    "INSERT INTO migrations (migration_name) VALUES (%s)",
                    (migration_file,)
                )
                conn.commit()
            return True
        except Exception as e:
            print(f"Migration failed: {e}")
            return False
    
    def apply_pending_migrations(self) -> None:
        """Apply all pending migrations."""
        applied = self.get_applied_migrations()
        migration_files = sorted(self.migrations_dir.glob("*.sql"))
        
        for mig_file in migration_files:
            if mig_file.name not in applied:
                self.apply_migration(mig_file.name)
```

---

## 6. LOGGING & ERROR HANDLING

### 6.1 Structured Logging Example
```python
"""Example of proper logging and error handling."""

import logging
from core.exceptions import ValidationError, UserNotFoundError
from services.user_service import UserService

logger = logging.getLogger(__name__)

def handle_user_registration(username: str, email: str, password: str):
    """Handle user registration with proper error handling."""
    
    user_service = UserService()
    
    try:
        logger.info(f"Registration attempt for username: {username}")
        user = user_service.register_user(username, email, password)
        logger.info(f"User registered successfully: {username} ({user['id']})")
        return {"status": "success", "user_id": user['id']}
    
    except ValidationError as e:
        logger.warning(f"Registration validation failed for {username}: {str(e)}")
        return {"status": "error", "message": str(e)}
    
    except Exception as e:
        logger.error(f"Unexpected error during registration: {str(e)}", exc_info=True)
        return {"status": "error", "message": "Registration failed. Please try again later."}


def handle_user_login(username: str, password: str):
    """Handle user login with proper error handling."""
    
    user_service = UserService()
    
    try:
        logger.info(f"Login attempt for username: {username}")
        user = user_service.authenticate_user(username, password)
        logger.info(f"User logged in: {username}")
        return {"status": "success", "user": user}
    
    except UserNotFoundError:
        logger.warning(f"Login failed: user not found - {username}")
        return {"status": "error", "message": "Invalid credentials"}
    
    except ValidationError:
        logger.warning(f"Login failed: invalid credentials - {username}")
        return {"status": "error", "message": "Invalid credentials"}
    
    except Exception as e:
        logger.error(f"Unexpected error during login: {str(e)}", exc_info=True)
        return {"status": "error", "message": "Login failed. Please try again later."}
```

---

## 7. TESTING STRATEGY

### 7.1 Unit Tests (`tests/test_auth.py`)
```python
"""Unit tests for authentication."""

import pytest
from core.security import PasswordValidator, PasswordHasher, InputValidator
from services.user_service import UserService
from core.exceptions import ValidationError


class TestPasswordValidator:
    """Test password validation rules."""
    
    def test_password_too_short(self):
        validator = PasswordValidator(min_length=8)
        is_valid, msg = validator.validate("short")
        assert not is_valid
        assert "8 characters" in msg
    
    def test_password_missing_uppercase(self):
        validator = PasswordValidator(require_uppercase=True)
        is_valid, msg = validator.validate("password123!")
        assert not is_valid
        assert "uppercase" in msg.lower()
    
    def test_password_valid(self):
        validator = PasswordValidator()
        is_valid, msg = validator.validate("ValidPassword123!")
        assert is_valid
        assert msg == ""


class TestPasswordHasher:
    """Test password hashing and verification."""
    
    def test_hash_password(self):
        password = "TestPassword123!"
        hashed = PasswordHasher.hash_password(password)
        assert hashed != password
        assert len(hashed) > 20
    
    def test_verify_password_success(self):
        password = "TestPassword123!"
        hashed = PasswordHasher.hash_password(password)
        assert PasswordHasher.verify_password(password, hashed)
    
    def test_verify_password_failure(self):
        password = "TestPassword123!"
        hashed = PasswordHasher.hash_password(password)
        assert not PasswordHasher.verify_password("WrongPassword123!", hashed)


class TestInputValidator:
    """Test input validation."""
    
    def test_valid_username(self):
        is_valid, msg = InputValidator.is_valid_username("john_doe")
        assert is_valid
    
    def test_invalid_username_too_short(self):
        is_valid, msg = InputValidator.is_valid_username("ab")
        assert not is_valid
    
    def test_invalid_username_special_chars(self):
        is_valid, msg = InputValidator.is_valid_username("john@doe")
        assert not is_valid
    
    def test_valid_email(self):
        is_valid, msg = InputValidator.is_valid_email("john@example.com")
        assert is_valid
    
    def test_invalid_email(self):
        is_valid, msg = InputValidator.is_valid_email("invalid.email")
        assert not is_valid
```

### 7.2 Integration Tests (`tests/test_database.py`)
```python
"""Integration tests for database operations."""

import pytest
from database.repositories import UserRepository
from config.settings import DevelopmentConfig
from database.connection import DatabaseConnection


@pytest.fixture(scope="module")
def setup_db():
    """Setup database connection for tests."""
    config = DevelopmentConfig.from_env()
    config_dict = {
        'host': config.DB_HOST,
        'port': config.DB_PORT,
        'user': config.DB_USER,
        'password': config.DB_PASSWORD,
        'database': config.DB_NAME
    }
    DatabaseConnection.initialize(config_dict, pool_size=1)
    yield
    # Teardown


@pytest.fixture
def user_repo():
    """Create user repository for tests."""
    return UserRepository()


class TestUserRepository:
    """Test user repository operations."""
    
    def test_create_user(self, user_repo):
        user = user_repo.create("testuser", "test@example.com", "hashed_password")
        assert user is not None
        assert user['username'] == "testuser"
    
    def test_get_user_by_username(self, user_repo):
        user_repo.create("findme", "find@example.com", "hashed")
        user = user_repo.get_by_username("findme")
        assert user is not None
        assert user['email'] == "find@example.com"
    
    def test_update_user_email(self, user_repo):
        user_repo.create("updateme", "old@example.com", "hashed")
        user = user_repo.get_by_username("updateme")
        user_repo.update(user['id'], email="new@example.com")
        updated = user_repo.get_by_username("updateme")
        assert updated['email'] == "new@example.com"
```

### 7.3 Running Tests
```bash
# Install pytest
pip install pytest pytest-cov

# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=core --cov=database --cov=services

# Run specific test file
pytest tests/test_auth.py

# Run specific test class
pytest tests/test_auth.py::TestPasswordValidator
```

---

## 8. STEP-BY-STEP IMPLEMENTATION PLAN

### Phase 1: Foundation (Week 1)
**Objective**: Set up modern project structure and core security

1. **Create new directory structure**
   ```bash
   mkdir -p config database core services utils ui tests migrations logs
   ```

2. **Create `requirements.txt`**
   ```
   mysql-connector-python==8.0.33
   bcrypt==4.0.1
   python-dotenv==1.0.0
   customtkinter==5.2.0
   Pillow==9.5.0
   pytest==7.3.1
   pytest-cov==4.1.0
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create configuration files**
   - [ ] `config/settings.py`
   - [ ] `config/__init__.py`
   - [ ] `.env.example` (template)
   - [ ] `.gitignore` (exclude .env, logs, __pycache__)

5. **Create security module**
   - [ ] `core/security.py` (hashing, validation)
   - [ ] `core/exceptions.py` (custom exceptions)
   - [ ] `core/__init__.py`

6. **Create logging module**
   - [ ] `utils/logger.py`
   - [ ] `utils/validators.py`
   - [ ] `utils/__init__.py`

### Phase 2: Database Layer (Week 2)
**Objective**: Refactor database access with connection pooling

1. **Update database schema**
   - [ ] Create migration files in `migrations/`
   - [ ] Add audit_logs table
   - [ ] Add constraints and indexes
   - [ ] Update column types and naming

2. **Create database layer**
   - [ ] `database/connection.py` (connection pooling)
   - [ ] `database/models.py` (dataclasses)
   - [ ] `database/repositories.py` (DAO pattern)
   - [ ] `database/migrations.py` (migration system)
   - [ ] `database/__init__.py`

3. **Refactor `data_manager.py`**
   - [ ] Replace with repository pattern
   - [ ] Use parameterized queries
   - [ ] Add logging

### Phase 3: Business Logic (Week 3)
**Objective**: Extract business logic into services

1. **Create service layer**
   - [ ] `services/user_service.py`
   - [ ] `services/content_service.py`
   - [ ] `services/goal_service.py`
   - [ ] `services/__init__.py`

2. **Refactor authentication**
   - [ ] Use `UserService` for auth
   - [ ] Replace plaintext passwords with hashed
   - [ ] Add validation

3. **Update data access**
   - [ ] Replace `data_manager` calls with service calls
   - [ ] Update all module imports

### Phase 4: UI Refactoring (Week 4)
**Objective**: Organize and improve UI code

1. **Create base UI components**
   - [ ] `ui/base_window.py` (base class)
   - [ ] `ui/components/buttons.py`
   - [ ] `ui/components/forms.py`
   - [ ] `ui/components/cards.py`

2. **Organize UI files**
   - [ ] Move auth screens to `ui/auth_ui/`
   - [ ] Move main screens to `ui/main_ui/`
   - [ ] Update imports

3. **Error handling in UI**
   - [ ] Proper exception handling
   - [ ] User-friendly error messages
   - [ ] Logging of UI events

### Phase 5: Testing & Documentation (Week 5)
**Objective**: Add tests and documentation

1. **Create test suite**
   - [ ] `tests/test_auth.py` (auth tests)
   - [ ] `tests/test_database.py` (DB tests)
   - [ ] `tests/test_validators.py` (input tests)
   - [ ] `tests/fixtures.py` (test fixtures)

2. **Documentation**
   - [ ] Update `README.md`
   - [ ] Add docstrings to all functions
   - [ ] Create `INSTALLATION.md`
   - [ ] Create `API.md` (service documentation)

3. **Run tests**
   - [ ] Aim for 80%+ coverage
   - [ ] Fix any failures

### Phase 6: Migration & Deployment (Week 6)
**Objective**: Migrate old system to new structure

1. **Data migration**
   - [ ] Backup old database
   - [ ] Hash existing passwords
   - [ ] Migrate data to new schema

2. **Testing**
   - [ ] Integration testing with new structure
   - [ ] Performance testing
   - [ ] User acceptance testing

3. **Deployment**
   - [ ] Update configuration
   - [ ] Deploy with Docker (optional)
   - [ ] Monitor logs

---

## 9. MIGRATION CHECKLIST

### Before Starting
- [ ] Backup database
- [ ] Create git branch for development
- [ ] Test current system thoroughly
- [ ] Document current behavior

### Phase 1-2
- [ ] Setup new directory structure
- [ ] Install dependencies
- [ ] Create configuration system
- [ ] Implement security module
- [ ] Create database layer

### Phase 3-4
- [ ] Create services
- [ ] Refactor authentication
- [ ] Update UI imports
- [ ] Test each module

### Phase 5
- [ ] Write tests
- [ ] Achieve test coverage
- [ ] Fix issues
- [ ] Document code

### Phase 6
- [ ] Migrate data
- [ ] Test end-to-end
- [ ] Deploy to production
- [ ] Monitor system

---

## 10. KEY BENEFITS SUMMARY

| Area | Improvement |
|------|-------------|
| **Security** | Bcrypt hashing, input validation, parameterized queries, no SQL injection |
| **Maintainability** | Modular structure, clear separation of concerns, reusable components |
| **Scalability** | Connection pooling, service layer, repository pattern |
| **Testing** | Unit tests, integration tests, 80%+ coverage |
| **Logging** | Structured logging, error tracking, audit trail |
| **Performance** | Optimized queries, connection pooling, proper indexing |
| **Configuration** | Environment variables, multi-environment support |
| **Documentation** | Docstrings, README, API docs, examples |

---

## 11. QUICK START FOR IMPLEMENTATION

### Get Started Today

1. **Create folder structure:**
```bash
cd /path/to/project
mkdir -p config core database services utils ui tests migrations logs
```

2. **Copy provided code examples:**
- Start with `config/settings.py`
- Add `core/security.py`
- Add `utils/logger.py`

3. **Test each module:**
```bash
python -m config.settings
python -c "from core.security import PasswordHasher; print('OK')"
```

4. **Gradually refactor existing modules:**
- Update `data_manager.py` to use new repository pattern
- Update authentication to use `UserService`
- Update UI to use new services

5. **Run tests:**
```bash
pip install pytest
pytest tests/
```

---

**Need help with specific implementation? Refer to the detailed code examples in Section 3.**
