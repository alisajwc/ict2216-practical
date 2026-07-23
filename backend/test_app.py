import unittest

from app import ValidationError, validate_search_term


class ValidateSearchTermTests(unittest.TestCase):
    def test_accepts_and_normalizes_expected_search_text(self):
        self.assertEqual(validate_search_term("  OWASP   Top 10  "), "OWASP Top 10")
        self.assertEqual(validate_search_term("C++ & C#"), "C++ & C#")
        self.assertEqual(validate_search_term("cafe\N{COMBINING ACUTE ACCENT}"), "caf\N{LATIN SMALL LETTER E WITH ACUTE}")

    def test_rejects_non_string_empty_and_oversized_values(self):
        for value in (None, 42, "", " ", "a" * 101):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validate_search_term(value)

    def test_rejects_markup_and_injection_metacharacters(self):
        for value in ("<script>alert(1)</script>", "' OR 1=1; --", "$(whoami)"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validate_search_term(value)

    def test_rejects_control_and_format_characters(self):
        for value in ("hello\nworld", "hello\u202eworld", "hello\u200bworld"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                validate_search_term(value)


if __name__ == "__main__":
    unittest.main()
