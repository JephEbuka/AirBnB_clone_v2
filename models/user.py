#!/usr/bin/python3
"""User model."""
from sqlalchemy import Column, String
from sqlalchemy.orm import relationship

from models.base_model import STORAGE_TYPE, Base, BaseModel


class User(BaseModel, Base):
    """A person who can own places and write reviews."""

    if STORAGE_TYPE == 'db':
        __tablename__ = 'users'
        email = Column(String(128), nullable=False)
        password = Column(String(128), nullable=False)
        first_name = Column(String(128), nullable=True)
        last_name = Column(String(128), nullable=True)
        places = relationship('Place', back_populates='user',
                              cascade='all, delete-orphan')
        reviews = relationship('Review', back_populates='user',
                               cascade='all, delete-orphan')
    else:
        email = ""
        password = ""
        first_name = ""
        last_name = ""
