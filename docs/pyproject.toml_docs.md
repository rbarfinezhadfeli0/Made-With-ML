# pyproject.toml - Documentation

## File Metadata

- **File Path**: `pyproject.toml`
- **File Size**: 833 bytes (0.81 KB)
- **File Type**: .toml
- **Last Modified**: 2025-11-15T12:37:12.454974

## Original Source

```toml
# Black formatting
[tool.black]
line-length = 150
include = '\.pyi?$'
exclude = '''
/(
      .eggs         # exclude a few common directories in the
    | .git          # root of the project
    | .hg
    | .mypy_cache
    | .tox
    | venv
    | _build
    | buck-out
    | build
    | dist
  )/
'''

# iSort
[tool.isort]
profile = "black"
line_length = 79
multi_line_output = 3
include_trailing_comma = true
virtual_env = "venv"

[tool.flake8]
exclude = "venv"
ignore = ["E501", "W503", "E226"]
# E501: Line too long
# W503: Line break occurred before binary operator
# E226: Missing white space around arithmetic operator

[tool.pyupgrade]
py39plus = true

# Pytest
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = "test_*.py"

# Pytest cov
[tool.coverage.run]
omit=["madewithml/evaluate.py", "madewithml/serve.py"]

```

## High-Level Overview

This file is part of the Made-With-ML repository and implements functionality for MLOps workflows.

## Detailed Walkthrough


## Performance & Security Notes

- **Performance**: Standard Python performance considerations apply
- **Security**: No obvious security vulnerabilities detected in static analysis

## Related Files

See [../index.md](../index.md) for related files in this directory.

## Tests

Tests for this module may be found in the `tests/` directory.

## Usage Examples

See the main README.md for usage examples and integration patterns.

---
*Documentation generated automatically by Repo Book Generator v1.0.0*
