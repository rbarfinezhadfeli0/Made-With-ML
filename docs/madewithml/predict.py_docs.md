# Documentation: madewithml/predict.py

## File Metadata

- **Path**: `madewithml/predict.py`
- **Filename**: `predict.py`
- **Directory**: `madewithml`
- **Size**: 5393 characters
- **Type**: .py

## Original Source

Link to source: [madewithml/predict.py](../madewithml/predict.py)

```
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List
from urllib.parse import urlparse

import numpy as np
import ray
import typer
from numpyencoder import NumpyEncoder
from ray.air import Result
from ray.train.torch.torch_checkpoint import TorchCheckpoint
from typing_extensions import Annotated

from madewithml.config import logger, mlflow
from madewithml.data import CustomPreprocessor
from madewithml.models import FinetunedLLM
from madewithml.utils import collate_fn

# Initialize Typer CLI app
app = typer.Typer()


def decode(indices: Iterable[Any], index_to_class: Dict) -> List:
    """Decode indices to labels.

    Args:
        indices (Iterable[Any]): Iterable (list, array, etc.) with indices.
        index_to_class (Dict): mapping between indices and labels.

    Returns:
        List: list of labels.
    """
    return [index_to_class[index] for index in indices]


def format_prob(prob: Iterable, index_to_class: Dict) -> Dict:
    """Format probabilities to a dictionary mapping class label to probability.

    Args:
        prob (Iterable): probabilities.
        index_to_class (Dict): mapping between indices and labels.

    Returns:
        Dict: Dictionary mapping class label to probability.
    """
    d = {}
    for i, item in enumerate(prob):
        d[index_to_class[i]] = item
    return d


class TorchPredictor:
    def __init__(self, preprocessor, model):
        self.preprocessor = preprocessor
        self.model = model
        self.model.eval()

    def __call__(self, batch):
        results = self.model.predict(collate_fn(batch))
        return {"output": results}

    def predict_proba(self, batch):
        results = self.model.predict_proba(collate_fn(batch))
        return {"output": results}

    def get_preprocessor(self):
        return self.preprocessor

    @classmethod
    def from_checkpoint(cls, checkpoint):
        metadata = checkpoint.get_metadata()
        preprocessor = CustomPreprocessor(class_to_index=metadata["class_to_index"])
        model = FinetunedLLM.load(Path(checkpoint.path, "args.json"), Path(checkpoint.path, "model.pt"))
        return cls(preprocessor=preprocessor, model=model)


def predict_proba(
    ds: ray.data.dataset.Dataset,
    predictor: TorchPredictor,
) -> List:  # pragma: no cover, tested with inference workload
    """Predict tags (with probabilities) for input data from a dataframe.

    Args:
        df (pd.DataFrame): dataframe with input features.
        predictor (TorchPredictor): loaded predictor from a checkpoint.

    Returns:
        List: list of predicted labels.
    """
    preprocessor = predictor.get_preprocessor()
    preprocessed_ds = preprocessor.transform(ds)
    outputs = preprocessed_ds.map_batches(predictor.predict_proba)
    y_prob = np.array([d["output"] for d in outputs.take_all()])
    results = []
    for i, prob in enumerate(y_prob):
        tag = preprocessor.index_to_class[prob.argmax()]
        results.append({"prediction": tag, "probabilities": format_prob(prob, preprocessor.index_to_class)})
    return results


@app.command()
def get_best_run_id(experiment_name: str = "", metric: str = "", mode: str = "") -> str:  # pragma: no cover, mlflow logic
    """Get the best run_id from an MLflow experiment.

    Args:
        experiment_name (str): name of the experiment.
        metric (str): metric to filter by.
        mode (str): direction of metric (ASC/DESC).

    Returns:
        str: best run id from experiment.
    """
    sorted_runs = mlflow.search_runs(
        experiment_names=[experiment_name],
        order_by=[f"metrics.{metric} {mode}"],
    )
    run_id = sorted_runs.iloc[0].run_id
    print(run_id)
    return run_id


def get_best_checkpoint(run_id: str) -> TorchCheckpoint:  # pragma: no cover, mlflow logic
    """Get the best checkpoint from a specific run.

    Args:
        run_id (str): ID of the run to get the best checkpoint from.

    Returns:
        TorchCheckpoint: Best checkpoint from the run.
    """
    artifact_dir = urlparse(mlflow.get_run(run_id).info.artifact_uri).path  # get path from mlflow
    results = Result.from_path(artifact_dir)
    return results.best_checkpoints[0][0]


@app.command()
def predict(
    run_id: Annotated[str, typer.Option(help="id of the specific run to load from")] = None,
    title: Annotated[str, typer.Option(help="project title")] = None,
    description: Annotated[str, typer.Option(help="project description")] = None,
) -> Dict:  # pragma: no cover, tested with inference workload
    """Predict the tag for a project given it's title and description.

    Args:
        run_id (str): id of the specific run to load from. Defaults to None.
        title (str, optional): project title. Defaults to "".
        description (str, optional): project description. Defaults to "".

    Returns:
        Dict: prediction results for the input data.
    """
    # Load components
    best_checkpoint = get_best_checkpoint(run_id=run_id)
    predictor = TorchPredictor.from_checkpoint(best_checkpoint)

    # Predict
    sample_ds = ray.data.from_items([{"title": title, "description": description, "tag": "other"}])
    results = predict_proba(ds=sample_ds, predictor=predictor)
    logger.info(json.dumps(results, cls=NumpyEncoder, indent=2))
    return results


if __name__ == "__main__":  # pragma: no cover, application
    app()
  # Truncate very large files

```

## High-Level Overview

This is a Python module that forms part of the Made With ML MLOps platform.

**Classes defined** (3):
- `label`
- `label`
- `TorchPredictor`

**Functions defined** (11):
- `decode`
- `format_prob`
- `__init__`
- `__call__`
- `predict_proba`
- `get_preprocessor`
- `from_checkpoint`
- `predict_proba`
- `get_best_run_id`
- `get_best_checkpoint`
- `predict`


## Detailed Walkthrough

This section provides an in-depth analysis of every component in this file.

### Class: `TorchPredictor`

- **Method** `__call__(self, batch)`
- **Method** `predict_proba(self, batch)`
- **Method** `get_preprocessor(self)`
- **Method** `from_checkpoint(cls, checkpoint)`

### Function: `decode(indices: Iterable[Any], index_to_class: Dict)`

### Function: `format_prob(prob: Iterable, index_to_class: Dict)`


## Design & Architecture

### Role in Project

This file plays a critical role in the overall architecture of the Made With ML project, which is a comprehensive MLOps platform for building production-grade machine learning applications.

### Dependencies

Python dependencies:

- `import json`
- `from pathlib import Path`
- `from typing import Any, Dict, Iterable, List`
- `from urllib.parse import urlparse`
- `import numpy as np`
- `import ray`
- `import typer`
- `from numpyencoder import NumpyEncoder`
- `from ray.air import Result`
- `from ray.train.torch.torch_checkpoint import TorchCheckpoint`
- `from typing_extensions import Annotated`
- `from madewithml.config import logger, mlflow`
- `from madewithml.data import CustomPreprocessor`
- `from madewithml.models import FinetunedLLM`
- `from madewithml.utils import collate_fn`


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

- [evaluate.py](./evaluate.py_docs.md)
- [data.py](./data.py_docs.md)
- [tune.py](./tune.py_docs.md)
- [train.py](./train.py_docs.md)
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
