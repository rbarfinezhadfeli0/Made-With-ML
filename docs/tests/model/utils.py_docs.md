# utils.py - Documentation

## File Metadata

- **File Path**: `tests/model/utils.py`
- **File Size**: 274 bytes (0.27 KB)
- **File Type**: .py
- **Last Modified**: 2025-11-15T12:37:12.478974

## Original Source

```py
import ray

from madewithml import predict


def get_label(text, predictor):
    sample_ds = ray.data.from_items([{"title": text, "description": "", "tag": "other"}])
    results = predict.predict_proba(ds=sample_ds, predictor=predictor)
    return results[0]["prediction"]

```

## High-Level Overview

This Python module contains 1 functions and 0 classes.\n\n**Key Dependencies**: madewithml, ray\n\nThis file is part of the Made-With-ML repository and implements functionality for MLOps workflows.

## Detailed Walkthrough

### Functions\n\n#### `get_label()`\n\n- **Line**: 6\n- **Arguments**: text, predictor\n- **Description**: No documentation\n\n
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
