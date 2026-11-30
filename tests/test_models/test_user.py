#!/usr/bin/python3
"""Verify the User model's columns and inherited behavior."""

from models.user import User
from tests.helpers import StorageTestCase
from tests.model_cases import ModelContractMixin


class TestUser(ModelContractMixin, StorageTestCase):
    """Exercise User through shared file storage."""

    model_class = User
    table = "users"
    columns = {
        "email": (str, False),
        "password": (str, False),
        "first_name": (str, True),
        "last_name": (str, True),
    }

    def test_string_lengths(self):
        """Every User string column holds 128 characters."""
        for name in self.columns:
            with self.subTest(column=name):
                self.assertEqual(User.__table__.columns[name].type.length,
                                 128)
