#!/usr/bin/python3
"""Shared model attributes and serialization."""
from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

TIMESTAMPS = ('created_at', 'updated_at')
# Kept separately so tests that patch "datetime" cannot break isinstance.
_DATETIME = datetime


class BaseModel:
    """Common attributes for every model, with either storage engine."""

    id = Column(String(60), primary_key=True, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __init__(self, *args, **kwargs):
        """Create an instance, setting attributes from kwargs if given."""
        for key, value in kwargs.items():
            if key in ('__class__', '_sa_instance_state'):
                continue
            if key in TIMESTAMPS and isinstance(value, str):
                value = datetime.fromisoformat(value)
            setattr(self, key, value)
        if not isinstance(self.__dict__.get('id'), str):
            self.id = str(uuid4())
        now = datetime.now()
        for key in TIMESTAMPS:
            if not isinstance(self.__dict__.get(key), _DATETIME):
                setattr(self, key, now)

    def _attributes(self):
        """Return the instance attributes without SQLAlchemy state."""
        return {key: value for key, value in self.__dict__.items()
                if key != '_sa_instance_state'}

    def __str__(self):
        """Return [<class name>] (<id>) <attributes>."""
        return '[{}] ({}) {}'.format(self.__class__.__name__, self.id,
                                     self._attributes())

    def save(self):
        """Refresh updated_at, register with storage and persist."""
        import models
        self.updated_at = datetime.now()
        models.storage.new(self)
        models.storage.save()

    def to_dict(self):
        """Return a JSON-ready dictionary of the instance attributes."""
        result = dict(self.__dict__)
        if '_sa_instance_state' in result:
            del result['_sa_instance_state']
        result['__class__'] = self.__class__.__name__
        for key in TIMESTAMPS:
            if isinstance(result.get(key), _DATETIME):
                result[key] = result[key].isoformat()
        return result

    def delete(self):
        """Delete the current instance from storage."""
        import models
        models.storage.delete(self)
