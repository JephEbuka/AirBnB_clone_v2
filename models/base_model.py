#!/usr/bin/python3
"""Shared model attributes and serialization."""
from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class BaseModel:
    """Common attributes for models using either storage engine."""
    id = Column(String(60), primary_key=True, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __init__(self, *args, **kwargs):
        if kwargs:
            for key, value in kwargs.items():
                if key == '__class__' or key == '_sa_instance_state':
                    continue
                if key in ('created_at', 'updated_at') and isinstance(value, str):
                    value = datetime.fromisoformat(value)
                setattr(self, key, value)
        if not getattr(self, 'id', None) or not isinstance(self.id, str):
            self.id = str(uuid4())
        if not isinstance(getattr(self, 'created_at', None), datetime):
            self.created_at = datetime.utcnow()
        if not isinstance(getattr(self, 'updated_at', None), datetime):
            self.updated_at = datetime.utcnow()

    def __str__(self):
        return '[{}] ({}) {}'.format(self.__class__.__name__, self.id,
                                     self.__dict__)

    def save(self):
        import models
        self.updated_at = datetime.utcnow()
        models.storage.new(self)
        models.storage.save()

    def to_dict(self):
        result = dict(self.__dict__)
        result.pop('_sa_instance_state', None)
        result['__class__'] = self.__class__.__name__
        for key in ('created_at', 'updated_at'):
            if isinstance(result.get(key), datetime):
                result[key] = result[key].isoformat()
        return result

    def delete(self):
        import models
        models.storage.delete(self)
