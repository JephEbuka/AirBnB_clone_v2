#!/usr/bin/python3
"""Verify the SQLAlchemy DBStorage engine (runs only with DBStorage)."""

import os
import unittest

import models
from models.amenity import Amenity
from models.city import City
from models.place import Place
from models.review import Review
from models.state import State
from models.user import User

USING_DB = os.getenv("HBNB_TYPE_STORAGE") == "db"


class TestDBStorageDocs(unittest.TestCase):
    """Checks that do not need a database connection."""

    def test_module_and_class_docstrings(self):
        """The engine module and class are documented."""
        from models.engine import db_storage
        self.assertTrue(db_storage.__doc__)
        self.assertTrue(db_storage.DBStorage.__doc__)

    def test_public_methods_exist(self):
        """DBStorage exposes the storage API used by the models."""
        from models.engine.db_storage import DBStorage
        for name in ("all", "new", "save", "delete", "reload", "close"):
            with self.subTest(method=name):
                self.assertTrue(callable(getattr(DBStorage, name)))


@unittest.skipIf(not USING_DB, "DBStorage is not the active engine")
class TestDBStorage(unittest.TestCase):
    """Exercise DBStorage against the configured MySQL database."""

    def setUp(self):
        """Use the shared storage and remember objects to clean up."""
        self.storage = models.storage
        self.created = []

    def tearDown(self):
        """Delete every object this test saved."""
        for obj in reversed(self.created):
            self.storage.delete(obj)
        self.storage.save()

    def keep(self, obj):
        """Save an object and register it for cleanup."""
        self.storage.new(obj)
        self.storage.save()
        self.created.append(obj)
        return obj

    def make_state(self, name="California"):
        """Persist and return a State."""
        return self.keep(State(name=name))

    def test_storage_is_dbstorage(self):
        """models.storage is a DBStorage instance."""
        from models.engine.db_storage import DBStorage
        self.assertIsInstance(self.storage, DBStorage)

    def test_all_returns_dict(self):
        """all() returns a dictionary."""
        self.assertIsInstance(self.storage.all(), dict)

    def test_new_and_save_adds_state(self):
        """A saved State appears in all() under Class.id."""
        before = len(self.storage.all(State))
        state = self.make_state()
        objects = self.storage.all(State)
        self.assertEqual(len(objects), before + 1)
        self.assertIs(objects["State." + state.id], state)

    def test_all_accepts_class_name_string(self):
        """all() accepts a class name as a string."""
        state = self.make_state()
        self.assertIn("State." + state.id, self.storage.all("State"))

    def test_all_filters_by_class(self):
        """all(cls) returns only objects of that class."""
        self.make_state()
        for obj in self.storage.all(State).values():
            self.assertIsInstance(obj, State)

    def test_delete_removes_object(self):
        """delete() followed by save() removes the row."""
        state = State(name="Temporary")
        self.storage.new(state)
        self.storage.save()
        self.storage.delete(state)
        self.storage.save()
        self.assertNotIn("State." + state.id, self.storage.all(State))

    def test_delete_none_does_nothing(self):
        """delete(None) is accepted and changes nothing."""
        before = len(self.storage.all())
        self.storage.delete(None)
        self.assertEqual(len(self.storage.all()), before)

    def test_state_city_relationship(self):
        """A City saved with state_id appears in State.cities."""
        state = self.make_state("Nevada")
        city = self.keep(City(name="Reno", state_id=state.id))
        self.assertIn(city, state.cities)

    def test_place_user_review_and_amenity(self):
        """Places, reviews and amenities link through relationships."""
        state = self.make_state("Texas")
        city = self.keep(City(name="Austin", state_id=state.id))
        user = self.keep(User(email="a@b.com", password="pwd"))
        place = self.keep(Place(city_id=city.id, user_id=user.id,
                                name="Loft"))
        review = self.keep(Review(text="Great", place_id=place.id,
                                  user_id=user.id))
        amenity = self.keep(Amenity(name="Wifi"))
        place.amenities.append(amenity)
        self.storage.save()
        self.assertIn(place, user.places)
        self.assertIn(review, place.reviews)
        self.assertIn(amenity, place.amenities)

    def test_saved_object_has_timestamps(self):
        """Saved objects keep their id and timestamps."""
        state = self.make_state("Utah")
        restored = self.storage.all(State)["State." + state.id]
        self.assertEqual(restored.id, state.id)
        self.assertIsNotNone(restored.created_at)
        self.assertIsNotNone(restored.updated_at)


if __name__ == "__main__":
    unittest.main()
