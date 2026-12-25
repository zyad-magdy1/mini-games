"""Focused tests for player input validation."""

import unittest

from utils.validators import validate_email, validate_username


class ValidatorTests(unittest.TestCase):
    def test_valid_username_is_trimmed(self) -> None:
        self.assertEqual(validate_username("  player_1  "), "player_1")

    def test_username_rejects_short_value(self) -> None:
        with self.assertRaises(ValueError):
            validate_username("ab")

    def test_username_rejects_long_value(self) -> None:
        with self.assertRaises(ValueError):
            validate_username("x" * 21)

    def test_username_rejects_spaces_and_symbols(self) -> None:
        for username in ("two words", "bad!name"):
            with self.subTest(username=username), self.assertRaises(ValueError):
                validate_username(username)

    def test_valid_email_is_trimmed(self) -> None:
        self.assertEqual(validate_email(" person@example.com "), "person@example.com")

    def test_invalid_email_is_rejected(self) -> None:
        for email in ("", "person@", "person.example.com", "a b@example.com"):
            with self.subTest(email=email), self.assertRaises(ValueError):
                validate_email(email)


if __name__ == "__main__":
    unittest.main()
