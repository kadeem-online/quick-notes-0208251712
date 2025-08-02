"""
This is the main file for the models subpackage of the application. It offers a 
centralized place to import models for the application.
"""

# standard library imports
from datetime import datetime
from typing import List

# third-party imports
from flask_login import UserMixin
from sqlalchemy import (DateTime, ForeignKey, Integer, String, Text)
from sqlalchemy.orm import (Mapped, mapped_column, relationship)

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

    # relationships
    notes: Mapped[List["Note"]] = relationship(back_populates="user")


class Note(db.Model):
    """
    Notes model for the application, represents the notes table in the database.
    """

    # set table name
    __tablename__ = "notes"

    # create columns
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    title: Mapped[str] = mapped_column(
        String, nullable=True
    )
    content: Mapped[str] = mapped_column(
        Text, nullable=None
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id")
    )

    # relationship
    user: Mapped["User"] = relationship(back_populates="notes")
