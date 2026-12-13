#!/usr/bin/env python
"""Syntax validation script for Python files.

Usage:
    python scripts/syntax_check.py <file1.py> [file2.py ...]

Validates that Python files have valid syntax using ast.parse().
Useful after editing Hermes core files with sed or other tools.
"""

import ast
import sys
from pathlib import Path


def check_syntax(file_path: str) -> bool:
    """Check if a Python file has valid syntax."""
    path = Path(file_path)
    if not path.exists():
        print(f"❌ File not found: {file_path}")
        return False

    try:
        source = path.read_text(encoding='utf-8')
        ast.parse(source)
        print(f"✅ {file_path}: Syntax OK")
        return True
    except SyntaxError as e:
        print(f"❌ {file_path}: Syntax error at line {e.lineno}, column {e.offset}")
        print(f"   {e.msg}: {e.text.strip() if e.text else 'N/A'}")
        return False


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/syntax_check.py <file1.py> [file2.py ...]")
        sys.exit(1)

    results = []
    for file_path in sys.argv[1:]:
        results.append(check_syntax(file_path))

    if all(results):
        print(f"\n✅ All {len(results)} file(s) passed syntax check")
        sys.exit(0)
    else:
        failed = sum(1 for r in results if not r)
        print(f"\n❌ {failed} of {len(results)} file(s) failed syntax check")
        sys.exit(1)


if __name__ == "__main__":
    main()