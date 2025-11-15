# Documentation: tests/code/test_data.py

## File Metadata

- **Path**: `tests/code/test_data.py`
- **Filename**: `test_data.py`
- **Directory**: `tests/code`
- **Size**: 1745 characters
- **Type**: .py

## Original Source

Link to source: [tests/code/test_data.py](../../tests/code/test_data.py)

```
import pandas as pd
import pytest
import ray

from madewithml import data


@pytest.fixture(scope="module")
def df():
    data = [{"title": "a0", "description": "b0", "tag": "c0"}]
    df = pd.DataFrame(data)
    return df


@pytest.fixture(scope="module")
def class_to_index():
    class_to_index = {"c0": 0, "c1": 1}
    return class_to_index


def test_load_data(dataset_loc):
    num_samples = 10
    ds = data.load_data(dataset_loc=dataset_loc, num_samples=num_samples)
    assert ds.count() == num_samples


def test_stratify_split():
    n_per_class = 10
    targets = n_per_class * ["c1"] + n_per_class * ["c2"]
    ds = ray.data.from_items([dict(target=t) for t in targets])
    train_ds, test_ds = data.stratify_split(ds, stratify="target", test_size=0.5)
    train_target_counts = train_ds.to_pandas().target.value_counts().to_dict()
    test_target_counts = test_ds.to_pandas().target.value_counts().to_dict()
    assert train_target_counts == test_target_counts


@pytest.mark.parametrize(
    "text, sw, clean_text",
    [
        ("hi", [], "hi"),
        ("hi you", ["you"], "hi"),
        ("hi yous", ["you"], "hi yous"),
    ],
)
def test_clean_text(text, sw, clean_text):
    assert data.clean_text(text=text, stopwords=sw) == clean_text


def test_preprocess(df, class_to_index):
    assert "text" not in df.columns
    outputs = data.preprocess(df, class_to_index=class_to_index)
    assert set(outputs) == {"ids", "masks", "targets"}


def test_fit_transform(dataset_loc, preprocessor):
    ds = data.load_data(dataset_loc=dataset_loc)
    preprocessor = preprocessor.fit(ds)
    preprocessed_ds = preprocessor.transform(ds)
    assert len(preprocessor.class_to_index) == 4
    assert ds.count() == preprocessed_ds.count()
  # Truncate very large files

```

## High-Level Overview

This is a Python module that forms part of the Made With ML MLOps platform.

**Functions defined** (7):
- `df`
- `class_to_index`
- `test_load_data`
- `test_stratify_split`
- `test_clean_text`
- `test_preprocess`
- `test_fit_transform`


## Detailed Walkthrough

This section provides an in-depth analysis of every component in this file.

### Function: `df()`

### Function: `class_to_index()`

### Function: `test_load_data(dataset_loc)`

### Function: `test_stratify_split()`

### Function: `test_clean_text(text, sw, clean_text)`

### Function: `test_preprocess(df, class_to_index)`

### Function: `test_fit_transform(dataset_loc, preprocessor)`


## Design & Architecture

### Role in Project

This file plays a critical role in the overall architecture of the Made With ML project, which is a comprehensive MLOps platform for building production-grade machine learning applications.

### Dependencies

Python dependencies:

- `import pandas as pd`
- `import pytest`
- `import ray`
- `from madewithml import data`


### Integration Points

This file integrates with other components of the system through well-defined interfaces.

## Performance & Complexity

### Computational Complexity

The operations in this file have varying computational complexity depending on the specific functions and data structures used.

### Memory Implications

Memory usage patterns vary based on the operations performed. Care should be taken with large datasets or long-running operations.

### Scaling Behavior

This component is designed to scale with the needs of the application, utilizing distributed computing frameworks where appropriate.

## Security & Safety Considerations

### Security Analysis

**Authentication**: Proper authentication mechanisms should be in place when this file is used in production.

**Authorization**: Access controls must be enforced to ensure only authorized users can execute sensitive operations.

**Input Validation**: All user inputs should be validated to prevent injection attacks and other security vulnerabilities.

**Data Protection**: Sensitive data should be encrypted both at rest and in transit.

### Safety Considerations

Error handling is implemented to gracefully handle edge cases and unexpected inputs. Logging provides visibility into system behavior for debugging and monitoring.

## Testing & Usage Notes

### How to Test

Testing this component involves:

1. **Unit Tests**: Test individual functions in isolation
2. **Integration Tests**: Test interactions with other components
3. **End-to-End Tests**: Test complete workflows

### Usage Examples

Refer to the test files and documentation for usage examples specific to this file.

## Related Files

- [test_utils.py](./test_utils.py_docs.md)
- [test_predict.py](./test_predict.py_docs.md)
- [test_tune.py](./test_tune.py_docs.md)
- [test_train.py](./test_train.py_docs.md)
- [conftest.py](./conftest.py_docs.md)
- [utils.py](./utils.py_docs.md)

## Additional Documentation

For more information about this file, see:

- Project README
- Architecture documentation
- API documentation

## Maintenance & Extension

### How to Extend

To add new functionality to this file:

1. Review existing code patterns
2. Add appropriate tests
3. Update documentation
4. Follow coding standards

### Best Practices

- Follow PEP 8 for Python files
- Add comprehensive docstrings
- Include type hints
- Write tests for new functionality
- Keep functions focused and modular

---

*This documentation was automatically generated as part of the comprehensive repository documentation system.*
