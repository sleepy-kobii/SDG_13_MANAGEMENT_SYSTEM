"""Application configuration management for SDG 13 system."""

import os
from pathlib import Path
from typing import Optional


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
        config.DB_PORT = int(os.getenv("CLIMATE_DB_PORT", str(config.DB_PORT)))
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
