#!/usr/bin/python3
"""Verify the State model's columns, cities getter and behavior."""

from models.city import City
from models.state import State
from tests.helpers import StorageTestCase
from tests.model_cases import ModelContractMixin


class TestState(ModelContractMixin, StorageTestCase):
    """Exercise State through shared file storage."""

    model_class = State
    table = "states"
    columns = {"name": (str, False)}

    def test_cities_returns_only_linked_cities(self):
        """FileStorage cities getter filters City objects by state_id."""
        state, other = State(name="California"), State(name="Nevada")
        linked = City(name="San Francisco", state_id=state.id)
        unlinked = City(name="Reno", state_id=other.id)
        for obj in (state, other, linked, unlinked):
            obj.save()
        self.assertEqual(state.cities, [linked])
        self.assertEqual(other.cities, [unlinked])
