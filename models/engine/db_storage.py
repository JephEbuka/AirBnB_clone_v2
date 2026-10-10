#!/usr/bin/python3
"""SQLAlchemy / MySQL storage engine."""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.engine import URL
from models.base_model import Base


class DBStorage:
    __engine = None
    __session = None

    def __init__(self):
        url = URL.create(
            drivername='mysql+mysqldb',
            username=os.environ['HBNB_MYSQL_USER'],
            password=os.environ['HBNB_MYSQL_PWD'],
            host=os.environ['HBNB_MYSQL_HOST'],
            database=os.environ['HBNB_MYSQL_DB']
        )
        self.__engine = create_engine(url, pool_pre_ping=True)
        if os.getenv('HBNB_ENV') == 'test':
            from models import state, city, user, place, amenity, review
            Base.metadata.drop_all(self.__engine)

    def all(self, cls=None):
        from models.state import State
        from models.city import City
        from models.user import User
        from models.place import Place
        from models.amenity import Amenity
        from models.review import Review
        classes = (State, City, User, Place, Amenity, Review)
        if isinstance(cls, str):
            cls = next((c for c in classes if c.__name__ == cls), None)
            if cls is None:
                return {}
        selected = classes if cls is None else (cls,)
        result = {}
        for model in selected:
            for obj in self.__session.query(model).all():
                result['{}.{}'.format(model.__name__, obj.id)] = obj
        return result

    def new(self, obj):
        self.__session.add(obj)

    def save(self):
        self.__session.commit()

    def delete(self, obj=None):
        if obj is not None:
            self.__session.delete(obj)

    def reload(self):
        from models import state, city, user, place, review, amenity
        Base.metadata.create_all(self.__engine)
        factory = sessionmaker(bind=self.__engine, expire_on_commit=False)
        self.__session = scoped_session(factory)

    def close(self):
        self.__session.remove()
