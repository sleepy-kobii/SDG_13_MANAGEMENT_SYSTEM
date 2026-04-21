"""Security utilities: password hashing, validation, and encryption."""

import re
from typing import Tuple

try:
    import bcrypt
except ImportError:
    raise ImportError("bcrypt not installed. Run: pip install bcrypt")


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
        if not password:
            return False, "Password cannot be empty"
        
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
        if not username:
            return False, "Username cannot be empty"
        
        if not 3 <= len(username) <= 64:
            return False, "Username must be 3-64 characters"
        
        if not re.match(r'^[a-zA-Z0-9_-]+$', username):
            return False, "Username can only contain letters, numbers, hyphens, and underscores"
        
        return True, ""
    
    @staticmethod
    def is_valid_email(email: str) -> Tuple[bool, str]:
        """Validate email format."""
        if not email:
            return False, "Email cannot be empty"
        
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
        if not text:
            return ""
        
        text = str(text).strip()
        text = text.replace('\0', '')  # Remove null bytes
        return text[:max_length]
    
    @staticmethod
    def sanitize_title(title: str) -> str:
        """Sanitize title input (stricter than general text)."""
        return InputValidator.sanitize_text(title, max_length=255)
    
    @staticmethod
    def is_valid_date(date_str: str) -> Tuple[bool, str]:
        """Validate date format (YYYY-MM-DD)."""
        import datetime
        try:
            datetime.datetime.strptime(date_str, '%Y-%m-%d')
            return True, ""
        except ValueError:
            return False, "Date must be in YYYY-MM-DD format"
