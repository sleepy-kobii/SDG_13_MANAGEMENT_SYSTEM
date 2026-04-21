"""Business logic for user management."""

import logging
from typing import Optional, Dict
from security_module import PasswordHasher, PasswordValidator, InputValidator
from exceptions import ValidationError, UserNotFoundError
from database_layer import UserRepository
from config_settings import config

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
            New user data (without password)
            
        Raises:
            ValidationError: If input is invalid or user exists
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
            User data if authenticated (without password)
            
        Raises:
            UserNotFoundError: If user not found
            ValidationError: If password incorrect
        """
        # Get password hash
        password_hash = self.user_repo.get_password_hash(username)
        if not password_hash:
            logger.warning(f"Login attempt for non-existent user: {username}")
            raise UserNotFoundError(f"User '{username}' not found")
        
        # Verify password
        if not self.password_hasher.verify_password(password, password_hash):
            logger.warning(f"Failed login attempt for user: {username}")
            raise ValidationError("Incorrect password")
        
        # Get full user data (without password)
        user = self.user_repo.get_by_username(username)
        logger.info(f"User authenticated: {username}")
        return user
    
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
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'created_at': user['created_at']
        }
    
    def user_exists(self, username: str) -> bool:
        """Check if user exists."""
        return self.user_repo.get_by_username(username) is not None
