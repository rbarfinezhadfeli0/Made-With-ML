# Documentation: madewithml/evaluate.py

## File Metadata

- **Path**: `madewithml/evaluate.py`
- **Filename**: `evaluate.py`
- **Directory**: `madewithml`
- **Size**: 5632 characters
- **Type**: .py

## Original Source

Link to source: [madewithml/evaluate.py](../madewithml/evaluate.py)

```
import datetime
import json
from collections import OrderedDict
from typing import Dict

import numpy as np
import ray
import ray.train.torch  # NOQA: F401 (imported but unused)
import typer
from ray.data import Dataset
from sklearn.metrics import precision_recall_fscore_support
from snorkel.slicing import PandasSFApplier, slicing_function
from typing_extensions import Annotated

from madewithml import predict, utils
from madewithml.config import logger
from madewithml.predict import TorchPredictor

# Initialize Typer CLI app
app = typer.Typer()


def get_overall_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict:  # pragma: no cover, eval workload
    """Get overall performance metrics.

    Args:
        y_true (np.ndarray): ground truth labels.
        y_pred (np.ndarray): predicted labels.

    Returns:
        Dict: overall metrics.
    """
    metrics = precision_recall_fscore_support(y_true, y_pred, average="weighted")
    overall_metrics = {
        "precision": metrics[0],
        "recall": metrics[1],
        "f1": metrics[2],
        "num_samples": np.float64(len(y_true)),
    }
    return overall_metrics


def get_per_class_metrics(y_true: np.ndarray, y_pred: np.ndarray, class_to_index: Dict) -> Dict:  # pragma: no cover, eval workload
    """Get per class performance metrics.

    Args:
        y_true (np.ndarray): ground truth labels.
        y_pred (np.ndarray): predicted labels.
        class_to_index (Dict): dictionary mapping class to index.

    Returns:
        Dict: per class metrics.
    """
    per_class_metrics = {}
    metrics = precision_recall_fscore_support(y_true, y_pred, average=None)
    for i, _class in enumerate(class_to_index):
        per_class_metrics[_class] = {
            "precision": metrics[0][i],
            "recall": metrics[1][i],
            "f1": metrics[2][i],
            "num_samples": np.float64(metrics[3][i]),
        }
    sorted_per_class_metrics = OrderedDict(sorted(per_class_metrics.items(), key=lambda tag: tag[1]["f1"], reverse=True))
    return sorted_per_class_metrics


@slicing_function()
def nlp_llm(x):  # pragma: no cover, eval workload
    """NLP projects that use LLMs."""
    nlp_project = "natural-language-processing" in x.tag
    llm_terms = ["transformer", "llm", "bert"]
    llm_project = any(s.lower() in x.text.lower() for s in llm_terms)
    return nlp_project and llm_project


@slicing_function()
def short_text(x):  # pragma: no cover, eval workload
    """Projects with short titles and descriptions."""
    return len(x.text.split()) < 8  # less than 8 words


def get_slice_metrics(y_true: np.ndarray, y_pred: np.ndarray, ds: Dataset) -> Dict:  # pragma: no cover, eval workload
    """Get performance metrics for slices.

    Args:
        y_true (np.ndarray): ground truth labels.
        y_pred (np.ndarray): predicted labels.
        ds (Dataset): Ray dataset with labels.
    Returns:
        Dict: performance metrics for slices.
    """
    slice_metrics = {}
    df = ds.to_pandas()
    df["text"] = df["title"] + " " + df["description"]
    slices = PandasSFApplier([nlp_llm, short_text]).apply(df)
    for slice_name in slices.dtype.names:
        mask = slices[slice_name].astype(bool)
        if sum(mask):
            metrics = precision_recall_fscore_support(y_true[mask], y_pred[mask], average="micro")
            slice_metrics[slice_name] = {}
            slice_metrics[slice_name]["precision"] = metrics[0]
            slice_metrics[slice_name]["recall"] = metrics[1]
            slice_metrics[slice_name]["f1"] = metrics[2]
            slice_metrics[slice_name]["num_samples"] = len(y_true[mask])
    return slice_metrics


@app.command()
def evaluate(
    run_id: Annotated[str, typer.Option(help="id of the specific run to load from")] = None,
    dataset_loc: Annotated[str, typer.Option(help="dataset (with labels) to evaluate on")] = None,
    results_fp: Annotated[str, typer.Option(help="location to save evaluation results to")] = None,
) -> Dict:  # pragma: no cover, eval workload
    """Evaluate on the holdout dataset.

    Args:
        run_id (str): id of the specific run to load from. Defaults to None.
        dataset_loc (str): dataset (with labels) to evaluate on.
        results_fp (str, optional): location to save evaluation results to. Defaults to None.

    Returns:
        Dict: model's performance metrics on the dataset.
    """
    # Load
    ds = ray.data.read_csv(dataset_loc)
    best_checkpoint = predict.get_best_checkpoint(run_id=run_id)
    predictor = TorchPredictor.from_checkpoint(best_checkpoint)

    # y_true
    preprocessor = predictor.get_preprocessor()
    preprocessed_ds = preprocessor.transform(ds)
    values = preprocessed_ds.select_columns(cols=["targets"]).take_all()
    y_true = np.stack([item["targets"] for item in values])

    # y_pred
    predictions = preprocessed_ds.map_batches(predictor).take_all()
    y_pred = np.array([d["output"] for d in predictions])

    # Metrics
    metrics = {
        "timestamp": datetime.datetime.now().strftime("%B %d, %Y %I:%M:%S %p"),
        "run_id": run_id,
        "overall": get_overall_metrics(y_true=y_true, y_pred=y_pred),
        "per_class": get_per_class_metrics(y_true=y_true, y_pred=y_pred, class_to_index=preprocessor.class_to_index),
        "slices": get_slice_metrics(y_true=y_true, y_pred=y_pred, ds=ds),
    }
    logger.info(json.dumps(metrics, indent=2))
    if results_fp:  # pragma: no cover, saving results
        utils.save_dict(d=metrics, path=results_fp)
    return metrics


if __name__ == "__main__":  # pragma: no cover, checked during evaluation workload
    app()
  # Truncate very large files

```

## High-Level Overview

This is a Python module that forms part of the Made With ML MLOps platform.

**Classes defined** (4):
- `performance`
- `to`
- `metrics`
- `in`

**Functions defined** (6):
- `get_overall_metrics`
- `get_per_class_metrics`
- `nlp_llm`
- `short_text`
- `get_slice_metrics`
- `evaluate`


## Detailed Walkthrough

This section provides an in-depth analysis of every component in this file.

### Class: `in`

**Purpose**: NLP projects that use LLMs.



## Design & Architecture

### Role in Project

This file plays a critical role in the overall architecture of the Made With ML project, which is a comprehensive MLOps platform for building production-grade machine learning applications.

### Dependencies

Python dependencies:

- `import datetime`
- `import json`
- `from collections import OrderedDict`
- `from typing import Dict`
- `import numpy as np`
- `import ray`
- `import ray.train.torch  # NOQA: F401 (imported but unused)`
- `import typer`
- `from ray.data import Dataset`
- `from sklearn.metrics import precision_recall_fscore_support`
- `from snorkel.slicing import PandasSFApplier, slicing_function`
- `from typing_extensions import Annotated`
- `from madewithml import predict, utils`
- `from madewithml.config import logger`
- `from madewithml.predict import TorchPredictor`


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

- [data.py](./data.py_docs.md)
- [tune.py](./tune.py_docs.md)
- [train.py](./train.py_docs.md)
- [predict.py](./predict.py_docs.md)
- [serve.py](./serve.py_docs.md)
- [config.py](./config.py_docs.md)
- [__init__.py](./__init__.py_docs.md)
- [models.py](./models.py_docs.md)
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
