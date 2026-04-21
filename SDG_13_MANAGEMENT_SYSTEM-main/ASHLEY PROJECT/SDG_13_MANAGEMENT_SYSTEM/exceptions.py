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


class ConfigurationError(SDG13Exception):
    """Raised when configuration is invalid."""
    pass
