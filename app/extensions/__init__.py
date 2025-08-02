"""
This file managaes extensions used by the application. It also gives a centralized
place to import and instanciate them.
"""

# Third-party imports
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager


# SQLAlchemy instance
db = SQLAlchemy()

# Flask Migrate instance
migrate = Migrate()

# Flask-Login instance
login_manager = LoginManager()
login_manager.login_view = "auth.login"
