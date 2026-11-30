#!/usr/bin/python3
"""State model."""
from sqlalchemy import Column, String
from sqlalchemy.orm import relationship

from models.base_model import STORAGE_TYPE, Base, BaseModel


class State(BaseModel, Base):
    """A state that contains cities."""

    if STORAGE_TYPE == 'db':
        __tablename__ = 'states'
        name = Column(String(128), nullable=False)
        cities = relationship('City', back_populates='state',
                              cascade='all, delete-orphan')
    else:
        name = ""

        @property
        def cities(self):
            """Return the City objects whose state_id matches this State."""
            import models
            from models.city import City
            return [obj for obj in models.storage.all(City).values()
                    if obj.state_id == self.id]
