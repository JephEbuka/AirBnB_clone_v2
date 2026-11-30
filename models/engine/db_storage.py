#!/usr/bin/python3
"""SQLAlchemy / MySQL storage engine."""
import os

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import scoped_session, sessionmaker

from models.base_model import Base


class DBStorage:
    """Store model instances in a MySQL database through SQLAlchemy."""

    __engine = None
    __session = None

    def __init__(self):
        """Create the engine; drop all tables in the test environment."""
        url = URL.create(
            drivername='mysql+mysqldb',
            username=os.environ['HBNB_MYSQL_USER'],
            password=os.environ['HBNB_MYSQL_PWD'],
            host=os.environ['HBNB_MYSQL_HOST'],
            database=os.environ['HBNB_MYSQL_DB']
        )
        self.__engine = create_engine(url, pool_pre_ping=True)
        if os.getenv('HBNB_ENV') == 'test':
            self._load_models()
            Base.metadata.drop_all(self.__engine)

    @staticmethod
    def _load_models():
        """Import every mapped model and return them as a tuple."""
        from models.amenity import Amenity
        from models.city import City
        from models.place import Place
        from models.review import Review
        from models.state import State
        from models.user import User
        return (State, City, User, Place, Amenity, Review)

    def all(self, cls=None):
        """Return a dict of Class.id -> object, optionally for one class."""
        classes = self._load_models()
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
        """Add an object to the current session."""
        self.__session.add(obj)

    def save(self):
        """Commit all changes in the current session."""
        self.__session.commit()

    def delete(self, obj=None):
        """Delete an object from the current session if one is given."""
        if obj is not None:
            self.__session.delete(obj)

    def reload(self):
        """Create all tables and start a new thread-safe session."""
        self._load_models()
        Base.metadata.create_all(self.__engine)
        factory = sessionmaker(bind=self.__engine, expire_on_commit=False)
        self.__session = scoped_session(factory)

    def close(self):
        """Close the current session."""
        self.__session.remove()
