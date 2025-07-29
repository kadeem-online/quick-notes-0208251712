"""
This file contains the default configuration settings for the Flask application
"""

# standard library imports
import os


class DefaultConfig:
    """
    Default application configuration from which all other configurations inherit.
    """
    DEBUG = False
    TESTING = False
    ENV = os.getenv('FLASK_ENV', 'production')
    SECRET_KEY = os.getenv('SECRET_KEY', 'default_secret_key')
    STATIC_FOLDER = 'static'

    # vite settings
    VITE_MANIFEST_PATH = "app/static/dist/.vite/manifest.json"
    VITE_DEV_URL = os.getenv('VITE_DEV_URL', "http://localhost:5173")

    # SQLAlchemy settings
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL', 'sqlite:///quicknotes.db'
    )


class DevelopmentConfig(DefaultConfig):
    """
    Development configuration for the Flask application.
    """
    DEBUG = True
    ENV = "development"


class ProductionConfig(DefaultConfig):
    """
    Production configuration for the Flask application.
    """
    ENV = "production"


class TestingConfig(DefaultConfig):
    """
    Testing configuration for the Flask application.
    """
    TESTING = True
    ENV = "testing"
    DEBUG = True
