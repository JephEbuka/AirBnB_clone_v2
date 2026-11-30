#!/usr/bin/python3
"""Verify the Review model's columns and inherited behavior."""

from models.review import Review
from tests.helpers import StorageTestCase
from tests.model_cases import ModelContractMixin


class TestReview(ModelContractMixin, StorageTestCase):
    """Exercise Review through shared file storage."""

    model_class = Review
    table = "reviews"
    columns = {
        "text": (str, False),
        "place_id": (str, False),
        "user_id": (str, False),
    }
    foreign_keys = {"place_id": "places.id", "user_id": "users.id"}
