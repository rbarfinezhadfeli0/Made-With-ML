# conftest.py - Documentation

## File Metadata

- **File Path**: `tests/model/conftest.py`
- **File Size**: 529 bytes (0.52 KB)
- **File Type**: .py
- **Last Modified**: 2025-11-15T12:37:12.478974

## Original Source

```py
import pytest

from madewithml import predict
from madewithml.predict import TorchPredictor


def pytest_addoption(parser):
    parser.addoption("--run-id", action="store", default=None, help="Run ID of model to use.")


@pytest.fixture(scope="module")
def run_id(request):
    return request.config.getoption("--run-id")


@pytest.fixture(scope="module")
def predictor(run_id):
    best_checkpoint = predict.get_best_checkpoint(run_id=run_id)
    predictor = TorchPredictor.from_checkpoint(best_checkpoint)
    return predictor

```

## High-Level Overview

This Python module contains 3 functions and 0 classes.\n\n**Key Dependencies**: madewithml.predict, madewithml, pytest\n\nThis file is part of the Made-With-ML repository and implements functionality for MLOps workflows.

## Detailed Walkthrough

### Functions\n\n#### `pytest_addoption()`\n\n- **Line**: 7\n- **Arguments**: parser\n- **Description**: No documentation\n\n#### `run_id()`\n\n- **Line**: 12\n- **Arguments**: request\n- **Description**: No documentation\n\n#### `predictor()`\n\n- **Line**: 17\n- **Arguments**: run_id\n- **Description**: No documentation\n\n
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
