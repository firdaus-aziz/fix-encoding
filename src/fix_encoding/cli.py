"""Command-line interface for fix-encoding."""

import sys
from pathlib import Path

import click

from . import fix_encoding, has_non_ascii


def process_file(filepath: Path, dry_run: bool = False) -> tuple[bool, bool]:
    """
    Process a single file.

    Returns:
        (had_issues, was_fixed): Whether file had issues and whether it was fixed
    """
    try:
        content = filepath.read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        click.echo(f"  Error reading {filepath}: {e}", err=True)
        return False, False

    if not has_non_ascii(content):
        return False, False

    fixed_content = fix_encoding(content)

    if fixed_content == content:
        # No changes made despite having non-ASCII
        return True, False

    if not dry_run:
        try:
            filepath.write_text(fixed_content, encoding="utf-8")
        except Exception as e:
            click.echo(f"  Error writing {filepath}: {e}", err=True)
            return True, False

    return True, True


def find_markdown_files(directory: Path) -> list[Path]:
    """Find all markdown files in directory recursively."""
    return sorted(directory.rglob("*.md"))


@click.command()
@click.argument(
    "directory",
    default=".",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be fixed without making changes",
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="Show detailed output",
)
def main(directory: Path, dry_run: bool, verbose: bool) -> None:
    """Fix UTF-8 encoding issues in markdown files.

    DIRECTORY is the path to process (default: current directory).
    """
    click.echo(f"Fixing encoding in: {directory}")
    if dry_run:
        click.echo("(dry run - no changes will be made)")
    click.echo()

    files = find_markdown_files(directory)
    if not files:
        click.echo(f"No markdown files found in {directory}")
        sys.exit(0)

    click.echo(f"Found {len(files)} markdown file(s)")
    click.echo()

    fixed_count = 0
    skipped_count = 0

    for filepath in files:
        had_issues, was_fixed = process_file(filepath, dry_run=dry_run)

        if had_issues:
            if was_fixed:
                click.echo(f"Fixed: {filepath}")
                fixed_count += 1
            elif verbose:
                click.echo(f"Issues remain: {filepath}")
        else:
            skipped_count += 1
            if verbose:
                click.echo(f"Clean: {filepath}")

    click.echo()
    click.echo(f"Done. Fixed {fixed_count} file(s), skipped {skipped_count} clean file(s).")

    # Verify results
    click.echo()
    click.echo("Verifying...")

    remaining_issues = []
    for filepath in files:
        try:
            content = filepath.read_text(encoding="utf-8")
            if has_non_ascii(content):
                remaining_issues.append(filepath)
                # Show sample of remaining issues
                lines = content.split("\n")
                for i, line in enumerate(lines, 1):
                    if has_non_ascii(line):
                        # Truncate long lines
                        display_line = line[:80] + "..." if len(line) > 80 else line
                        click.echo(f"  {filepath}:{i}: {display_line}")
                        break  # Just show first issue per file
        except Exception:
            pass

    if not remaining_issues:
        click.echo("All files clean!")
    else:
        click.echo()
        click.echo(f"Warning: {len(remaining_issues)} file(s) still have non-ASCII characters.")
        click.echo("These may be intentional (e.g., non-English content) or need manual review.")


if __name__ == "__main__":
    main()
