"""Example unit tests for authentication and security."""

# TESTING GUIDE - Install pytest first:
# pip install pytest pytest-cov

# To run tests:
# pytest test_examples.py
# pytest test_examples.py -v  (verbose)
# pytest test_examples.py --cov (with coverage)

import pytest
from security_module import PasswordValidator, PasswordHasher, InputValidator
from exceptions import ValidationError


class TestPasswordValidator:
    """Test password validation rules."""
    
    def test_password_too_short(self):
        """Test password minimum length."""
        validator = PasswordValidator(min_length=8)
        is_valid, msg = validator.validate("short")
        assert not is_valid
        assert "8 characters" in msg
    
    def test_password_missing_uppercase(self):
        """Test password uppercase requirement."""
        validator = PasswordValidator(require_uppercase=True)
        is_valid, msg = validator.validate("password123!")
        assert not is_valid
        assert "uppercase" in msg.lower()
    
    def test_password_missing_number(self):
        """Test password number requirement."""
        validator = PasswordValidator(require_numbers=True)
        is_valid, msg = validator.validate("Password!")
        assert not is_valid
        assert "number" in msg.lower()
    
    def test_password_missing_special(self):
        """Test password special character requirement."""
        validator = PasswordValidator(require_special=True)
        is_valid, msg = validator.validate("Password123")
        assert not is_valid
        assert "special" in msg.lower()
    
    def test_password_empty(self):
        """Test password cannot be empty."""
        validator = PasswordValidator()
        is_valid, msg = validator.validate("")
        assert not is_valid
    
    def test_password_valid(self):
        """Test valid password."""
        validator = PasswordValidator()
        is_valid, msg = validator.validate("ValidPassword123!")
        assert is_valid
        assert msg == ""


class TestPasswordHasher:
    """Test password hashing and verification."""
    
    def test_hash_password(self):
        """Test password gets hashed."""
        password = "TestPassword123!"
        hashed = PasswordHasher.hash_password(password)
        assert hashed != password
        assert len(hashed) > 20
        assert "$2b$" in hashed  # bcrypt prefix
    
    def test_verify_password_success(self):
        """Test correct password verification."""
        password = "TestPassword123!"
        hashed = PasswordHasher.hash_password(password)
        assert PasswordHasher.verify_password(password, hashed)
    
    def test_verify_password_failure(self):
        """Test incorrect password fails."""
        password = "TestPassword123!"
        hashed = PasswordHasher.hash_password(password)
        assert not PasswordHasher.verify_password("WrongPassword123!", hashed)
    
    def test_hash_consistency(self):
        """Test that hashing is not deterministic (good for security)."""
        password = "TestPassword123!"
        hash1 = PasswordHasher.hash_password(password)
        hash2 = PasswordHasher.hash_password(password)
        assert hash1 != hash2
        assert PasswordHasher.verify_password(password, hash1)
        assert PasswordHasher.verify_password(password, hash2)


class TestInputValidator:
    """Test input validation."""
    
    def test_valid_username(self):
        """Test valid username."""
        is_valid, msg = InputValidator.is_valid_username("john_doe")
        assert is_valid
    
    def test_valid_username_with_dash(self):
        """Test username with dash."""
        is_valid, msg = InputValidator.is_valid_username("john-doe")
        assert is_valid
    
    def test_invalid_username_too_short(self):
        """Test username too short."""
        is_valid, msg = InputValidator.is_valid_username("ab")
        assert not is_valid
        assert "3-64" in msg
    
    def test_invalid_username_too_long(self):
        """Test username too long."""
        is_valid, msg = InputValidator.is_valid_username("a" * 100)
        assert not is_valid
    
    def test_invalid_username_special_chars(self):
        """Test username with special characters."""
        is_valid, msg = InputValidator.is_valid_username("john@doe")
        assert not is_valid
        assert "letters, numbers" in msg
    
    def test_empty_username(self):
        """Test empty username."""
        is_valid, msg = InputValidator.is_valid_username("")
        assert not is_valid
    
    def test_valid_email(self):
        """Test valid email."""
        is_valid, msg = InputValidator.is_valid_email("john@example.com")
        assert is_valid
    
    def test_valid_email_subdomain(self):
        """Test valid email with subdomain."""
        is_valid, msg = InputValidator.is_valid_email("john@mail.example.co.uk")
        assert is_valid
    
    def test_invalid_email_no_domain(self):
        """Test invalid email without domain."""
        is_valid, msg = InputValidator.is_valid_email("invalid.email")
        assert not is_valid
    
    def test_invalid_email_no_tld(self):
        """Test invalid email without TLD."""
        is_valid, msg = InputValidator.is_valid_email("invalid@example")
        assert not is_valid
    
    def test_invalid_email_spaces(self):
        """Test invalid email with spaces."""
        is_valid, msg = InputValidator.is_valid_email("invalid @example.com")
        assert not is_valid
    
    def test_empty_email(self):
        """Test empty email."""
        is_valid, msg = InputValidator.is_valid_email("")
        assert not is_valid
    
    def test_sanitize_text(self):
        """Test text sanitization."""
        text = "  hello world  "
        result = InputValidator.sanitize_text(text)
        assert result == "hello world"
    
    def test_sanitize_text_null_bytes(self):
        """Test sanitization removes null bytes."""
        text = "hello\x00world"
        result = InputValidator.sanitize_text(text)
        assert "\x00" not in result
    
    def test_sanitize_text_max_length(self):
        """Test text truncation."""
        text = "a" * 1000
        result = InputValidator.sanitize_text(text, max_length=100)
        assert len(result) == 100
    
    def test_valid_date(self):
        """Test valid date."""
        is_valid, msg = InputValidator.is_valid_date("2024-12-25")
        assert is_valid
    
    def test_invalid_date_format(self):
        """Test invalid date format."""
        is_valid, msg = InputValidator.is_valid_date("25/12/2024")
        assert not is_valid
    
    def test_invalid_date_value(self):
        """Test invalid date value."""
        is_valid, msg = InputValidator.is_valid_date("2024-13-45")
        assert not is_valid


# RUNNING TESTS EXAMPLES:
#
# Run all tests:
# $ pytest test_examples.py
#
# Run specific test class:
# $ pytest test_examples.py::TestPasswordValidator
#
# Run specific test:
# $ pytest test_examples.py::TestPasswordValidator::test_password_valid
#
# Run with verbose output:
# $ pytest test_examples.py -v
#
# Run with coverage report:
# $ pytest test_examples.py --cov=security_module --cov-report=html
#
# Run and stop on first failure:
# $ pytest test_examples.py -x
