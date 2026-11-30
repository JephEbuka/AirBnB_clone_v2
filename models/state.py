#!/usr/bin/python3
"""State model."""
import os

from sqlalchemy import Column, String
from sqlalchemy.orm import relationship

from models.base_model import Base, BaseModel


class State(BaseModel, Base):
    """A state that contains cities."""

    __tablename__ = 'states'
    name = Column(String(128), nullable=False)

    if os.getenv('HBNB_TYPE_STORAGE') == 'db':
        cities = relationship('City', backref='state',
                              cascade='all, delete, delete-orphan')
    else:
        @property
        def cities(self):
            """Return the City instances whose state_id is this State."""
            import models
            from models.city import City
            return [city for city in models.storage.all(City).values()
                    if city.state_id == self.id]
