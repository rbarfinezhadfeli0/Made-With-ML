# conftest.py - Documentation

## File Metadata

- **File Path**: `tests/data/conftest.py`
- **File Size**: 544 bytes (0.53 KB)
- **File Type**: .py
- **Last Modified**: 2025-11-15T12:37:12.477974

## Original Source

```py
import great_expectations as ge
import pandas as pd
import pytest


def pytest_addoption(parser):
    """Add option to specify dataset location when executing tests from CLI.
    Ex: pytest --dataset-loc=$DATASET_LOC tests/data --verbose --disable-warnings
    """
    parser.addoption("--dataset-loc", action="store", default=None, help="Dataset location.")


@pytest.fixture(scope="module")
def df(request):
    dataset_loc = request.config.getoption("--dataset-loc")
    df = ge.dataset.PandasDataset(pd.read_csv(dataset_loc))
    return df

```

## High-Level Overview

This Python module contains 2 functions and 0 classes.\n\n**Key Dependencies**: pytest, pandas, great_expectations\n\nThis file is part of the Made-With-ML repository and implements functionality for MLOps workflows.

## Detailed Walkthrough

### Functions\n\n#### `pytest_addoption()`\n\n- **Line**: 6\n- **Arguments**: parser\n- **Description**: Add option to specify dataset location when executing tests from CLI.
Ex: pytest --dataset-loc=$DATASET_LOC tests/data --verbose --disable-warnings\n\n#### `df()`\n\n- **Line**: 14\n- **Arguments**: request\n- **Description**: No documentation\n\n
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
