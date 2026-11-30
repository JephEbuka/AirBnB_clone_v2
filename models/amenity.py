#!/usr/bin/python3
"""Amenity model."""
from sqlalchemy import Column, String
from sqlalchemy.orm import relationship

from models.base_model import STORAGE_TYPE, Base, BaseModel


class Amenity(BaseModel, Base):
    """A feature a place can offer."""

    if STORAGE_TYPE == 'db':
        __tablename__ = 'amenities'
        name = Column(String(128), nullable=False)
        place_amenities = relationship('Place', secondary='place_amenity',
                                       back_populates='amenities',
                                       viewonly=False)
    else:
        name = ""
