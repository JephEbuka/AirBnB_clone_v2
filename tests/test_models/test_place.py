#!/usr/bin/python3
"""Verify the Place model's columns, relationships and behavior."""

from models import storage
from models.amenity import Amenity
from models.place import Place, place_amenity
from models.review import Review
from tests.helpers import StorageTestCase
from tests.model_cases import ModelContractMixin


class TestPlace(ModelContractMixin, StorageTestCase):
    """Exercise Place through shared file storage."""

    model_class = Place
    table = "places"
    columns = {
        "city_id": (str, False), "user_id": (str, False),
        "name": (str, False), "description": (str, True),
        "number_rooms": (int, False), "number_bathrooms": (int, False),
        "max_guest": (int, False), "price_by_night": (int, False),
        "latitude": (float, True), "longitude": (float, True),
    }
    foreign_keys = {"city_id": "cities.id", "user_id": "users.id"}

    def test_integer_columns_default_to_zero(self):
        """The four integer columns have a database default of 0."""
        columns = Place.__table__.columns
        for name in ("number_rooms", "number_bathrooms", "max_guest",
                     "price_by_night"):
            with self.subTest(column=name):
                self.assertEqual(columns[name].default.arg, 0)

    def test_place_amenity_table(self):
        """place_amenity links places and amenities with a composite key."""
        self.assertEqual(place_amenity.name, "place_amenity")
        self.assertEqual(set(place_amenity.columns.keys()),
                         {"place_id", "amenity_id"})
        targets = {"place_id": "places.id", "amenity_id": "amenities.id"}
        for name, target in targets.items():
            with self.subTest(column=name):
                column = place_amenity.columns[name]
                self.assertTrue(column.primary_key)
                self.assertFalse(column.nullable)
                self.assertEqual(column.type.length, 60)
                self.assertEqual({key.target_fullname
                                  for key in column.foreign_keys}, {target})

    def test_amenity_ids_assignment_round_trip(self):
        """An explicitly assigned amenity list survives saving and reload."""
        instance = Place()
        instance.amenity_ids = ["wifi-id", "parking-id"]
        instance.save()
        storage.all().clear()
        storage.reload()
        restored = storage.all()["Place." + instance.id]
        self.assertEqual(restored.amenity_ids, ["wifi-id", "parking-id"])
        self.assertEqual(Place.amenity_ids, [])

    def test_amenities_setter_accepts_only_amenities(self):
        """The setter stores Amenity ids once and ignores other objects."""
        place, wifi = Place(), Amenity(name="Wifi")
        wifi.save()
        place.amenities = wifi
        place.amenities = wifi
        place.amenities = "not an amenity"
        self.assertEqual(place.amenity_ids, [wifi.id])
        self.assertEqual(place.amenities, [wifi])
        self.assertEqual(Place.amenity_ids, [])

    def test_reviews_returns_only_linked_reviews(self):
        """FileStorage reviews getter filters Review objects by place_id."""
        place, other = Place(), Place()
        linked = Review(text="Great", place_id=place.id)
        unlinked = Review(text="Fine", place_id=other.id)
        for obj in (place, other, linked, unlinked):
            obj.save()
        self.assertEqual(place.reviews, [linked])
