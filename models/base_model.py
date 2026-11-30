#!/usr/bin/python3
"""Shared model attributes and serialization."""
import os
from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, String
from sqlalchemy.orm import declarative_base

STORAGE_TYPE = os.getenv('HBNB_TYPE_STORAGE')
TIMESTAMPS = ('created_at', 'updated_at')
# Kept separately so tests that patch "datetime" cannot break isinstance.
_DATETIME = datetime

if STORAGE_TYPE == 'db':
    Base = declarative_base()
else:
    Base = object


class BaseModel:
    """Common attributes for models using either storage engine."""

    if STORAGE_TYPE == 'db':
        id = Column(String(60), primary_key=True, nullable=False)
        created_at = Column(DateTime, nullable=False,
                            default=datetime.utcnow)
        updated_at = Column(DateTime, nullable=False,
                            default=datetime.utcnow)

    def __init__(self, *args, **kwargs):
        """Create a new instance, or rebuild one from a dictionary."""
        if kwargs:
            for key, value in kwargs.items():
                if key in ('__class__', '_sa_instance_state'):
                    continue
                if key in TIMESTAMPS and isinstance(value, str):
                    value = datetime.fromisoformat(value)
                setattr(self, key, value)
            if STORAGE_TYPE == 'db':
                self._fill_identity()
            return
        self._fill_identity()
        if STORAGE_TYPE != 'db':
            import models
            models.storage.new(self)

    def _fill_identity(self):
        """Set an id and timestamps that were not supplied."""
        if not isinstance(self.__dict__.get('id'), str):
            self.id = str(uuid4())
        now = datetime.now()
        for key in TIMESTAMPS:
            if not isinstance(self.__dict__.get(key), _DATETIME):
                setattr(self, key, now)

    def __str__(self):
        """Return [<class name>] (<id>) <attributes>."""
        return '[{}] ({}) {}'.format(self.__class__.__name__, self.id,
                                     self.__dict__)

    def save(self):
        """Refresh updated_at and persist through the storage engine."""
        import models
        self.updated_at = datetime.now()
        models.storage.new(self)
        models.storage.save()

    def to_dict(self):
        """Return a JSON-ready dictionary of the instance attributes."""
        result = dict(self.__dict__)
        result.pop('_sa_instance_state', None)
        result['__class__'] = self.__class__.__name__
        for key in TIMESTAMPS:
            if isinstance(result.get(key), _DATETIME):
                result[key] = result[key].isoformat()
        return result

    def delete(self):
        """Remove this instance from the storage engine."""
        import models
        models.storage.delete(self)
