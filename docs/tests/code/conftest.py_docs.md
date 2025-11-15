# conftest.py - Documentation

## File Metadata

- **File Path**: `tests/code/conftest.py`
- **File Size**: 268 bytes (0.26 KB)
- **File Type**: .py
- **Last Modified**: 2025-11-15T12:37:12.475974

## Original Source

```py
import pytest

from madewithml.data import CustomPreprocessor


@pytest.fixture
def dataset_loc():
    return "https://raw.githubusercontent.com/GokuMohandas/Made-With-ML/main/datasets/dataset.csv"


@pytest.fixture
def preprocessor():
    return CustomPreprocessor()

```

## High-Level Overview

This Python module contains 2 functions and 0 classes.\n\n**Key Dependencies**: madewithml.data, pytest\n\nThis file is part of the Made-With-ML repository and implements functionality for MLOps workflows.

## Detailed Walkthrough

### Functions\n\n#### `dataset_loc()`\n\n- **Line**: 7\n- **Arguments**: None\n- **Description**: No documentation\n\n#### `preprocessor()`\n\n- **Line**: 12\n- **Arguments**: None\n- **Description**: No documentation\n\n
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
