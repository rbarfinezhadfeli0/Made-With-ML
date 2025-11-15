# predict.py - Documentation

## File Metadata

- **File Path**: `madewithml/predict.py`
- **File Size**: 5,393 bytes (5.27 KB)
- **File Type**: .py
- **Last Modified**: 2025-11-15T12:37:12.434973

## Original Source

```py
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

```

## High-Level Overview

This Python module contains 11 functions and 1 classes.\n\n**Key Dependencies**: numpyencoder, ray.train.torch.torch_checkpoint, typing_extensions, ray.air, madewithml.config, madewithml.data, json, urllib.parse, pathlib, madewithml.models\n\nThis file is part of the Made-With-ML repository and implements functionality for MLOps workflows.

## Detailed Walkthrough

### Functions\n\n#### `decode()`\n\n- **Line**: 23\n- **Arguments**: indices, index_to_class\n- **Description**: Decode indices to labels.

Args:
    indices (Iterable[Any]): Iterable (list, array, etc.) with indices.
    index_to_class (Dict): mapping between indices and labels.

Returns:
    List: list of labe\n\n#### `format_prob()`\n\n- **Line**: 36\n- **Arguments**: prob, index_to_class\n- **Description**: Format probabilities to a dictionary mapping class label to probability.

Args:
    prob (Iterable): probabilities.
    index_to_class (Dict): mapping between indices and labels.

Returns:
    Dict: D\n\n#### `predict_proba()`\n\n- **Line**: 77\n- **Arguments**: ds, predictor\n- **Description**: Predict tags (with probabilities) for input data from a dataframe.

Args:
    df (pd.DataFrame): dataframe with input features.
    predictor (TorchPredictor): loaded predictor from a checkpoint.

Ret\n\n#### `get_best_run_id()`\n\n- **Line**: 102\n- **Arguments**: experiment_name, metric, mode\n- **Description**: Get the best run_id from an MLflow experiment.

Args:
    experiment_name (str): name of the experiment.
    metric (str): metric to filter by.
    mode (str): direction of metric (ASC/DESC).

Returns\n\n#### `get_best_checkpoint()`\n\n- **Line**: 122\n- **Arguments**: run_id\n- **Description**: Get the best checkpoint from a specific run.

Args:
    run_id (str): ID of the run to get the best checkpoint from.

Returns:
    TorchCheckpoint: Best checkpoint from the run.\n\n#### `predict()`\n\n- **Line**: 137\n- **Arguments**: run_id, title, description\n- **Description**: Predict the tag for a project given it's title and description.

Args:
    run_id (str): id of the specific run to load from. Defaults to None.
    title (str, optional): project title. Defaults to ""\n\n#### `__init__()`\n\n- **Line**: 53\n- **Arguments**: self, preprocessor, model\n- **Description**: No documentation\n\n#### `__call__()`\n\n- **Line**: 58\n- **Arguments**: self, batch\n- **Description**: No documentation\n\n#### `predict_proba()`\n\n- **Line**: 62\n- **Arguments**: self, batch\n- **Description**: No documentation\n\n#### `get_preprocessor()`\n\n- **Line**: 66\n- **Arguments**: self\n- **Description**: No documentation\n\n#### `from_checkpoint()`\n\n- **Line**: 70\n- **Arguments**: cls, checkpoint\n- **Description**: No documentation\n\n### Classes\n\n#### `TorchPredictor`\n\n- **Line**: 52\n- **Description**: No documentation\n\n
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
