#!/usr/bin/python3
"""City model."""
from sqlalchemy import Column, ForeignKey, String
from sqlalchemy.orm import relationship

from models.base_model import STORAGE_TYPE, Base, BaseModel


class City(BaseModel, Base):
    """A city that belongs to a state."""

    if STORAGE_TYPE == 'db':
        __tablename__ = 'cities'
        name = Column(String(128), nullable=False)
        state_id = Column(String(60), ForeignKey('states.id'),
                          nullable=False)
        state = relationship('State', back_populates='cities')
        places = relationship('Place', back_populates='cities',
                              cascade='all, delete-orphan')
    else:
        state_id = ""
        name = ""
