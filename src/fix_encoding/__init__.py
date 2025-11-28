"""
fix-encoding - Fix UTF-8 encoding issues (mojibake) in text files.

Uses ftfy for automatic mojibake detection/repair, with manual fallbacks
for edge cases like emoji-to-ASCII conversion.
"""

import re

import ftfy

__version__ = "0.1.0"

# Manual replacements for symbols that should become ASCII
# (ftfy fixes mojibake but preserves valid Unicode - we want ASCII output)
SYMBOL_REPLACEMENTS = {
    # Checkmarks and crosses
    "✅": "Yes",
    "❌": "No",
    "✓": "[done]",
    "☑": "[x]",
    "☐": "[ ]",

    # Arrows
    "→": "->",
    "←": "<-",
    "↑": "^",
    "↓": "v",
    "⇄": "<->",
    "⇒": "=>",
    "⇐": "<=",

    # Bullets and daggers
    "•": "*",
    "·": "*",
    "†": "*",
    "‡": "**",
    "§": "S",  # Section symbol

    # Dashes
    "—": "--",  # em dash
    "–": "-",   # en dash

    # Quotes (smart quotes to straight)
    "'": "'",
    "'": "'",
    """: '"',
    """: '"',

    # Math symbols
    "×": "x",
    "÷": "/",
    "≥": ">=",
    "≤": "<=",
    "≠": "!=",
    "±": "+/-",
    "¼": "1/4",
    "½": "1/2",
    "¾": "3/4",

    # Emoji
    "🛠️": "[dev]",
    "🛠": "[dev]",
    "⏳": "[pending]",
    "⚠️": "[!]",
    "⚠": "[!]",
    "ℹ️": "[i]",
    "ℹ": "[i]",

    # Misc
    "…": "...",
    "©": "(c)",
    "®": "(R)",
    "™": "(TM)",
    "°": " deg",
}

# Regex patterns for stubborn mojibake that ftfy might miss
REGEX_REPLACEMENTS = [
    # Corrupted arrow patterns (various encodings)
    (re.compile(r"â\*['\"]"), "->"),
    (re.compile(r"Ã¢â‚¬â„¢"), "'"),
    (re.compile(r"Ã¢â‚¬"), "-"),
    (re.compile(r"Ã--"), "x"),
    (re.compile(r"Ã—"), "x"),
    (re.compile(r"Ã‚Â§"), "S"),
    (re.compile(r"Ã‚Â¼"), "1/4"),
    (re.compile(r"Ã‚Â"), ""),
    (re.compile(r'"Ã‚\d+/\d+"?'), ""),  # Corrupted fractions
    # Triple-encoded garbage (Ã followed by control chars)
    (re.compile(r'"Ã.{1,3}\d+/\d+'), ""),  # e.g., "Ã‚1/4
    (re.compile(r"Ã[\x80-\xbf]"), ""),  # Ã followed by continuation byte
    # Cleanup remaining Â (C2 byte from broken UTF-8)
    (re.compile(r'"Â\d+/\d+'), ""),  # e.g., "Â1/4
    (re.compile(r"Â(?=\d|[^\w])"), ""),  # Â before digit or non-word char
]


def fix_encoding(text: str) -> str:
    """
    Fix encoding issues in text using ftfy and manual replacements.

    Args:
        text: Input text that may contain mojibake or Unicode symbols

    Returns:
        Fixed text with mojibake repaired and Unicode symbols converted to ASCII
    """
    # Step 1: Use ftfy to fix mojibake automatically
    # ftfy.fix_text handles most UTF-8 encoding issues
    fixed = ftfy.fix_text(
        text,
        normalization="NFC",  # Normalize to composed form
        explain=False,
    )

    # Step 2: Apply regex patterns for stubborn mojibake
    for pattern, replacement in REGEX_REPLACEMENTS:
        fixed = pattern.sub(replacement, fixed)

    # Step 3: Replace Unicode symbols with ASCII equivalents
    for symbol, replacement in SYMBOL_REPLACEMENTS.items():
        fixed = fixed.replace(symbol, replacement)

    return fixed


def has_non_ascii(text: str) -> bool:
    """Check if text contains non-ASCII characters."""
    return any(ord(char) > 127 for char in text)


__all__ = ["fix_encoding", "has_non_ascii", "__version__"]
