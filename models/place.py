#!/usr/bin/python3
"""Place model and place/amenity association table."""
from sqlalchemy import Column, Float, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship

from models.base_model import STORAGE_TYPE, Base, BaseModel

if STORAGE_TYPE == 'db':
    place_amenity = Table(
        'place_amenity', Base.metadata,
        Column('place_id', String(60), ForeignKey('places.id'),
               primary_key=True, nullable=False),
        Column('amenity_id', String(60), ForeignKey('amenities.id'),
               primary_key=True, nullable=False)
    )


class Place(BaseModel, Base):
    """A rentable place in a city."""

    if STORAGE_TYPE == 'db':
        __tablename__ = 'places'
        city_id = Column(String(60), ForeignKey('cities.id'),
                         nullable=False)
        user_id = Column(String(60), ForeignKey('users.id'),
                         nullable=False)
        name = Column(String(128), nullable=False)
        description = Column(String(1024), nullable=True)
        number_rooms = Column(Integer, nullable=False, default=0)
        number_bathrooms = Column(Integer, nullable=False, default=0)
        max_guest = Column(Integer, nullable=False, default=0)
        price_by_night = Column(Integer, nullable=False, default=0)
        latitude = Column(Float, nullable=True)
        longitude = Column(Float, nullable=True)
        user = relationship('User', back_populates='places')
        cities = relationship('City', back_populates='places')
        reviews = relationship('Review', back_populates='place',
                               cascade='all, delete-orphan')
        amenities = relationship('Amenity', secondary=place_amenity,
                                 back_populates='place_amenities',
                                 viewonly=False)
    else:
        city_id = ""
        user_id = ""
        name = ""
        description = ""
        number_rooms = 0
        number_bathrooms = 0
        max_guest = 0
        price_by_night = 0
        latitude = 0.0
        longitude = 0.0
        amenity_ids = []

        @property
        def reviews(self):
            """Return the Review objects whose place_id is this Place."""
            import models
            from models.review import Review
            return [obj for obj in models.storage.all(Review).values()
                    if obj.place_id == self.id]

        @property
        def amenities(self):
            """Return the Amenity objects linked through amenity_ids."""
            import models
            from models.amenity import Amenity
            return [obj for obj in models.storage.all(Amenity).values()
                    if obj.id in self.amenity_ids]

        @amenities.setter
        def amenities(self, obj):
            """Link an Amenity by adding its id to amenity_ids."""
            from models.amenity import Amenity
            if not isinstance(obj, Amenity):
                return
            if 'amenity_ids' not in self.__dict__:
                self.amenity_ids = []
            if obj.id not in self.amenity_ids:
                self.amenity_ids.append(obj.id)
