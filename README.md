# fix-encoding

Fix UTF-8 encoding issues (mojibake) in markdown documentation files.

## Features

- **Automatic mojibake repair** using [ftfy](https://github.com/rspeer/python-ftfy)
- **Unicode to ASCII conversion** for symbols, emoji, and smart quotes
- **Cross-platform** - works on macOS, Linux, and Windows
- **Zero configuration** - just run it
- **Safe** - use `--dry-run` to preview changes

## Installation

No installation required. Just run with [uv](https://github.com/astral-sh/uv):

```bash
uv run fix-encoding.py
```

Or install ftfy and run with Python directly:

```bash
pip install ftfy
python fix-encoding.py
```

## Usage

```bash
# Fix all markdown files in current directory
uv run fix-encoding.py

# Fix specific directory
uv run fix-encoding.py ./docs

# Preview changes without modifying files
uv run fix-encoding.py --dry-run

# Verbose output
uv run fix-encoding.py -v
```

## What it fixes

### Mojibake (encoding corruption)

| Corrupted | Fixed |
|-----------|-------|
| `â€™` | `'` |
| `â€"` | `-` |
| `Ã©` | `é` |
| `âœ…` | `Yes` |

### Unicode symbols to ASCII

| Unicode | ASCII |
|---------|-------|
| `✅` `✓` | `Yes` `[done]` |
| `❌` | `No` |
| `→` `←` `↑` `↓` | `->` `<-` `^` `v` |
| `•` `†` | `*` |
| `—` `–` | `--` `-` |
| `'` `'` `"` `"` | `'` `'` `"` `"` |
| `≥` `≤` | `>=` `<=` |
| `×` | `x` |

## Requirements

- Python 3.10+
- ftfy (automatically installed when using `uv run`)

## License

MIT
