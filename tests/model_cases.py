#!/usr/bin/python3
"""Reusable behavior checks for each concrete AirBnB model class."""

from datetime import datetime, timedelta
import json
from unittest.mock import patch
from uuid import UUID

from models import storage
from models.base_model import Base, BaseModel


class ModelContractMixin:
    """Check a concrete model against inherited and declared behavior.

    Subclasses set ``model_class``, ``table`` (the table name),
    ``columns`` (name -> (python type, nullable)) and ``foreign_keys``
    (column name -> "table.column").
    """

    foreign_keys = {}

    def test_inherits_base_model_then_base(self):
        """The model inherits BaseModel and Base, in that order."""
        bases = self.model_class.__bases__
        self.assertEqual(bases, (BaseModel, Base))
        self.assertFalse(issubclass(BaseModel, Base))

    def test_table_name(self):
        """The model maps to the required table."""
        self.assertEqual(self.model_class.__tablename__, self.table)
        self.assertEqual(self.model_class.__table__.name, self.table)

    def test_inherited_columns(self):
        """id, created_at and updated_at come from BaseModel."""
        columns = self.model_class.__table__.columns
        self.assertTrue(columns["id"].primary_key)
        self.assertFalse(columns["id"].nullable)
        self.assertEqual(columns["id"].type.length, 60)
        for name in ("created_at", "updated_at"):
            with self.subTest(column=name):
                self.assertIs(columns[name].type.python_type, datetime)
                self.assertFalse(columns[name].nullable)

    def test_declared_columns(self):
        """Each declared column has the required type and nullability."""
        columns = self.model_class.__table__.columns
        for name, (python_type, nullable) in self.columns.items():
            with self.subTest(column=name):
                self.assertIn(name, columns)
                self.assertIs(columns[name].type.python_type, python_type)
                self.assertEqual(columns[name].nullable, nullable)

    def test_foreign_keys(self):
        """Foreign key columns point at the required table columns."""
        columns = self.model_class.__table__.columns
        for name, target in self.foreign_keys.items():
            with self.subTest(column=name):
                targets = {key.target_fullname
                           for key in columns[name].foreign_keys}
                self.assertEqual(targets, {target})

    def test_inheritance_identity_and_timestamps(self):
        """Each concrete model has BaseModel identity and datetime fields."""
        instance = self.model_class()
        self.assertIsInstance(instance, BaseModel)
        self.assertIsInstance(instance.id, str)
        self.assertEqual(UUID(instance.id).version, 4)
        self.assertNotEqual(instance.id, self.model_class().id)
        self.assertIsInstance(instance.created_at, datetime)
        self.assertIsInstance(instance.updated_at, datetime)

    def test_kwargs_set_attributes_and_identity(self):
        """Keyword arguments become attributes; identity is generated."""
        instance = self.model_class(custom_text="From kwargs")
        self.assertEqual(instance.custom_text, "From kwargs")
        self.assertEqual(UUID(instance.id).version, 4)
        self.assertIsInstance(instance.created_at, datetime)

    def test_registered_only_after_save(self):
        """Construction does not register; save() does."""
        instance = self.model_class()
        key = "{}.{}".format(self.model_class.__name__, instance.id)
        self.assertNotIn(key, storage.all())
        instance.save()
        self.assertIs(storage.all()[key], instance)

    def test_to_dict_serializes_only_instance_attributes(self):
        """Unset columns and SQLAlchemy state are not serialized."""
        instance = self.model_class()
        self.assertEqual(set(instance.to_dict()),
                         {"id", "created_at", "updated_at", "__class__"})
        instance.custom_text = "Example value"
        result = instance.to_dict()
        self.assertEqual(result["__class__"], self.model_class.__name__)
        self.assertEqual(result["custom_text"], "Example value")
        self.assertEqual(result["created_at"], instance.created_at.isoformat())
        self.assertNotIn("_sa_instance_state", result)
        self.assertEqual(json.loads(json.dumps(result)), result)
        self.assertNotIn("__class__", instance.__dict__)

    def test_string_representation_uses_concrete_class(self):
        """The string shows the class, the id and the attributes."""
        instance = self.model_class()
        attributes = {key: value for key, value in instance.__dict__.items()
                      if key != "_sa_instance_state"}
        expected = "[{}] ({}) {}".format(
            self.model_class.__name__, instance.id, attributes)
        self.assertEqual(str(instance), expected)
        self.assertNotIn("_sa_instance_state", str(instance))

    def test_reconstruction_preserves_data(self):
        """Dictionary reconstruction copies data and does not register."""
        instance = self.model_class()
        instance.custom_text = "Restored value"
        data = instance.to_dict()
        restored = self.model_class(**data)
        self.assertIsNot(restored, instance)
        self.assertIs(type(restored), self.model_class)
        self.assertEqual(restored.to_dict(), data)
        self.assertEqual(storage.all(), {})

    def test_save_and_reload_preserve_concrete_model(self):
        """Storage recreates the correct concrete class with saved values."""
        instance = self.model_class()
        instance.custom_text = "Saved model"
        instance.custom_number = 89
        instance.save()
        expected = instance.to_dict()
        key = "{}.{}".format(self.model_class.__name__, instance.id)
        storage.all().clear()
        storage.reload()
        restored = storage.all()[key]
        self.assertIs(type(restored), self.model_class)
        self.assertEqual(restored.to_dict(), expected)
        self.assertIsInstance(restored.created_at, datetime)
        self.assertIsInstance(restored.updated_at, datetime)

    def test_save_refreshes_updated_at(self):
        """An inherited save refreshes updated_at and retains created_at."""
        instance = self.model_class()
        created = instance.created_at
        later = instance.updated_at + timedelta(days=1)
        with patch("models.base_model.datetime") as clock:
            clock.now.return_value = later
            instance.save()
        self.assertEqual(instance.updated_at, later)
        self.assertEqual(instance.created_at, created)

    def test_delete_removes_from_storage(self):
        """delete() removes the instance from storage."""
        instance = self.model_class()
        instance.save()
        instance.delete()
        key = "{}.{}".format(self.model_class.__name__, instance.id)
        self.assertNotIn(key, storage.all())

    def test_instance_changes_do_not_leak(self):
        """Assigning a column on one object does not affect another."""
        instance = self.model_class()
        for name, (python_type, _) in self.columns.items():
            setattr(instance, name, python_type(1))
        later = self.model_class()
        for name in self.columns:
            with self.subTest(column=name):
                self.assertNotIn(name, later.__dict__)
                self.assertIsNone(getattr(later, name))
