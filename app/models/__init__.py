"""
This is the main file for the models subpackage of the application. It offers a 
centralized place to import models for the application.
"""

# standard library imports
from datetime import datetime

# third-party imports
from flask_login import UserMixin
from sqlalchemy import (Integer, String, DateTime)
from sqlalchemy.orm import (Mapped, mapped_column)

# local application imports
from app.extensions import db


class User(db.Model, UserMixin):
    """
    User model for the application, represents the users table in the database.
    """
    # set the table name
    __tablename__ = 'users'

    # create the columns for the database table
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    username: Mapped[str] = mapped_column(
        String(64), nullable=False, unique=True
    )
    hashed_password: Mapped[str] = mapped_column(
        String(128), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now, nullable=False
    )
