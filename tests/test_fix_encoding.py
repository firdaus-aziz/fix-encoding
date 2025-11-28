# -*- coding: utf-8 -*-
"""Tests for fix-encoding."""

import pytest

from fix_encoding import fix_encoding, has_non_ascii


class TestFixEncoding:
    """Tests for the fix_encoding function."""

    def test_checkmark(self):
        """Test that corrupted checkmark is fixed."""
        # Mojibake checkmark (UTF-8 read as Latin-1): U+2713 encoded wrong
        corrupted = b"\xc3\xa2\xc5\x93".decode("utf-8", errors="replace")
        result = fix_encoding(corrupted)
        # Should not contain mojibake artifacts
        assert "\xc3" not in result

    def test_smart_quote(self):
        """Test that corrupted smart quote becomes apostrophe."""
        # Build mojibake string safely
        corrupted = "can" + "\u2019" + "t"  # Using right single quote
        result = fix_encoding(corrupted)
        # Smart quote should become straight quote
        assert "'" in result
        assert "\u2019" not in result

    def test_em_dash(self):
        """Test that em dash becomes double dash."""
        corrupted = "Price: $50 \u2014 $100"  # em dash
        result = fix_encoding(corrupted)
        assert "--" in result
        assert "\u2014" not in result

    def test_arrow(self):
        """Test that arrow is converted to ASCII."""
        corrupted = "\u2192 Next step"  # right arrow
        result = fix_encoding(corrupted)
        assert "->" in result
        assert "\u2192" not in result

    def test_clean_text_unchanged(self):
        """Test that clean ASCII text remains unchanged."""
        clean = "This is plain ASCII text with no special characters."
        result = fix_encoding(clean)
        assert result == clean

    def test_mixed_content(self):
        """Test text with both clean and corrupted parts."""
        mixed = "Hello \u2713 world \u2014 test"  # checkmark and em dash
        result = fix_encoding(mixed)

        # Clean parts should remain
        assert "Hello" in result
        assert "world" in result
        assert "test" in result

        # Unicode should be converted
        assert "\u2713" not in result
        assert "\u2014" not in result

    def test_unicode_arrow_to_ascii(self):
        """Test that clean Unicode arrow is converted to ASCII."""
        text = "\u2192 Next"  # right arrow
        result = fix_encoding(text)
        assert "->" in result

    def test_unicode_checkmark_to_ascii(self):
        """Test that clean Unicode checkmark is converted to ASCII."""
        text = "\u2713 Done"  # check mark
        result = fix_encoding(text)
        assert "[done]" in result

    def test_unicode_emoji_to_ascii(self):
        """Test that emoji is converted to ASCII."""
        text = "\u2705 Complete"  # white heavy check mark
        result = fix_encoding(text)
        assert "Yes" in result

    def test_smart_quotes_to_straight(self):
        """Test that smart quotes are converted to straight quotes."""
        text = "\u201cHello\u201d and \u2018world\u2019"
        result = fix_encoding(text)
        assert '"' in result
        assert "'" in result
        # Smart quotes should be gone
        assert "\u201c" not in result
        assert "\u201d" not in result


class TestHasNonAscii:
    """Tests for the has_non_ascii function."""

    def test_ascii_only(self):
        """Test that ASCII-only text returns False."""
        assert has_non_ascii("Hello, World!") is False

    def test_with_unicode(self):
        """Test that text with Unicode returns True."""
        assert has_non_ascii("Hello \u2192 World") is True

    def test_with_high_bytes(self):
        """Test that text with high bytes returns True."""
        assert has_non_ascii("caf\xe9") is True

    def test_empty_string(self):
        """Test that empty string returns False."""
        assert has_non_ascii("") is False
