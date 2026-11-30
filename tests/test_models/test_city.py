#!/usr/bin/python3
"""Verify the City model's columns and inherited behavior."""

from models.city import City
from tests.helpers import StorageTestCase
from tests.model_cases import ModelContractMixin


class TestCity(ModelContractMixin, StorageTestCase):
    """Exercise City through shared file storage."""

    model_class = City
    table = "cities"
    columns = {"name": (str, False), "state_id": (str, False)}
    foreign_keys = {"state_id": "states.id"}
