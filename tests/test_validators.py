"""Tests for utility functions."""

import pytest

from utils.validators import validate_query, validate_filename, sanitize_text


class TestValidateQuery:
    def test_valid_query(self):
        is_valid, error = validate_query("What is the document about?")
        assert is_valid is True
        assert error is None

    def test_empty_query(self):
        is_valid, error = validate_query("")
        assert is_valid is False
        assert "empty" in error.lower()

    def test_whitespace_only(self):
        is_valid, error = validate_query("   ")
        assert is_valid is False

    def test_too_long(self):
        is_valid, error = validate_query("a" * 2001)
        assert is_valid is False
        assert "2000" in error

    def test_custom_max_length(self):
        is_valid, error = validate_query("hello", max_length=3)
        assert is_valid is False


class TestValidateFilename:
    def test_valid_pdf(self):
        is_valid, error = validate_filename("document.pdf")
        assert is_valid is True

    def test_not_pdf(self):
        is_valid, error = validate_filename("document.txt")
        assert is_valid is False
        assert "pdf" in error.lower()

    def test_empty(self):
        is_valid, error = validate_filename("")
        assert is_valid is False

    def test_too_long(self):
        is_valid, error = validate_filename("a" * 256 + ".pdf")
        assert is_valid is False

    def test_dangerous_chars(self):
        is_valid, error = validate_filename("doc<script>.pdf")
        assert is_valid is False
        assert "invalid" in error.lower()


class TestSanitizeText:
    def test_strips_whitespace(self):
        assert sanitize_text("  hello  ") == "hello"

    def test_removes_control_chars(self):
        assert sanitize_text("hello\x00world") == "helloworld"

    def test_preserves_newlines(self):
        assert sanitize_text("hello\nworld") == "hello\nworld"

    def test_empty(self):
        assert sanitize_text("") == ""
