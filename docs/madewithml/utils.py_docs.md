# utils.py - Documentation

## File Metadata

- **File Path**: `madewithml/utils.py`
- **File Size**: 3,824 bytes (3.73 KB)
- **File Type**: .py
- **Last Modified**: 2025-11-15T12:37:12.435973

## Original Source

```py
import json
import os
import random
from typing import Any, Dict, List

import numpy as np
import torch
from ray.data import DatasetContext
from ray.train.torch import get_device

from madewithml.config import mlflow

DatasetContext.get_current().execution_options.preserve_order = True


def set_seeds(seed: int = 42):
    """Set seeds for reproducibility."""
    np.random.seed(seed)
    random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed(seed)
    eval("setattr(torch.backends.cudnn, 'deterministic', True)")
    eval("setattr(torch.backends.cudnn, 'benchmark', False)")
    os.environ["PYTHONHASHSEED"] = str(seed)


def load_dict(path: str) -> Dict:
    """Load a dictionary from a JSON's filepath.

    Args:
        path (str): location of file.

    Returns:
        Dict: loaded JSON data.
    """
    with open(path) as fp:
        d = json.load(fp)
    return d


def save_dict(d: Dict, path: str, cls: Any = None, sortkeys: bool = False) -> None:
    """Save a dictionary to a specific location.

    Args:
        d (Dict): data to save.
        path (str): location of where to save the data.
        cls (optional): encoder to use on dict data. Defaults to None.
        sortkeys (bool, optional): whether to sort keys alphabetically. Defaults to False.
    """
    directory = os.path.dirname(path)
    if directory and not os.path.exists(directory):  # pragma: no cover
        os.makedirs(directory)
    with open(path, "w") as fp:
        json.dump(d, indent=2, fp=fp, cls=cls, sort_keys=sortkeys)
        fp.write("\n")


def pad_array(arr: np.ndarray, dtype=np.int32) -> np.ndarray:
    """Pad an 2D array with zeros until all rows in the
    2D array are of the same length as a the longest
    row in the 2D array.

    Args:
        arr (np.array): input array

    Returns:
        np.array: zero padded array
    """
    max_len = max(len(row) for row in arr)
    padded_arr = np.zeros((arr.shape[0], max_len), dtype=dtype)
    for i, row in enumerate(arr):
        padded_arr[i][: len(row)] = row
    return padded_arr


def collate_fn(batch: Dict[str, np.ndarray]) -> Dict[str, torch.Tensor]:  # pragma: no cover, air internal
    """Convert a batch of numpy arrays to tensors (with appropriate padding).

    Args:
        batch (Dict[str, np.ndarray]): input batch as a dictionary of numpy arrays.

    Returns:
        Dict[str, torch.Tensor]: output batch as a dictionary of tensors.
    """
    batch["ids"] = pad_array(batch["ids"])
    batch["masks"] = pad_array(batch["masks"])
    dtypes = {"ids": torch.int32, "masks": torch.int32, "targets": torch.int64}
    tensor_batch = {}
    for key, array in batch.items():
        tensor_batch[key] = torch.as_tensor(array, dtype=dtypes[key], device=get_device())
    return tensor_batch


def get_run_id(experiment_name: str, trial_id: str) -> str:  # pragma: no cover, mlflow functionality
    """Get the MLflow run ID for a specific Ray trial ID.

    Args:
        experiment_name (str): name of the experiment.
        trial_id (str): id of the trial.

    Returns:
        str: run id of the trial.
    """
    trial_name = f"TorchTrainer_{trial_id}"
    run = mlflow.search_runs(experiment_names=[experiment_name], filter_string=f"tags.trial_name = '{trial_name}'").iloc[0]
    return run.run_id


def dict_to_list(data: Dict, keys: List[str]) -> List[Dict[str, Any]]:
    """Convert a dictionary to a list of dictionaries.

    Args:
        data (Dict): input dictionary.
        keys (List[str]): keys to include in the output list of dictionaries.

    Returns:
        List[Dict[str, Any]]: output list of dictionaries.
    """
    list_of_dicts = []
    for i in range(len(data[keys[0]])):
        new_dict = {key: data[key][i] for key in keys}
        list_of_dicts.append(new_dict)
    return list_of_dicts

```

## High-Level Overview

This Python module contains 7 functions and 0 classes.\n\n**Key Dependencies**: os, madewithml.config, random, json, numpy, torch, typing, ray.train.torch, ray.data\n\nThis file is part of the Made-With-ML repository and implements functionality for MLOps workflows.

## Detailed Walkthrough

### Functions\n\n#### `set_seeds()`\n\n- **Line**: 16\n- **Arguments**: seed\n- **Description**: Set seeds for reproducibility.\n\n#### `load_dict()`\n\n- **Line**: 27\n- **Arguments**: path\n- **Description**: Load a dictionary from a JSON's filepath.

Args:
    path (str): location of file.

Returns:
    Dict: loaded JSON data.\n\n#### `save_dict()`\n\n- **Line**: 41\n- **Arguments**: d, path, cls, sortkeys\n- **Description**: Save a dictionary to a specific location.

Args:
    d (Dict): data to save.
    path (str): location of where to save the data.
    cls (optional): encoder to use on dict data. Defaults to None.
    \n\n#### `pad_array()`\n\n- **Line**: 58\n- **Arguments**: arr, dtype\n- **Description**: Pad an 2D array with zeros until all rows in the
2D array are of the same length as a the longest
row in the 2D array.

Args:
    arr (np.array): input array

Returns:
    np.array: zero padded array\n\n#### `collate_fn()`\n\n- **Line**: 76\n- **Arguments**: batch\n- **Description**: Convert a batch of numpy arrays to tensors (with appropriate padding).

Args:
    batch (Dict[str, np.ndarray]): input batch as a dictionary of numpy arrays.

Returns:
    Dict[str, torch.Tensor]: out\n\n#### `get_run_id()`\n\n- **Line**: 94\n- **Arguments**: experiment_name, trial_id\n- **Description**: Get the MLflow run ID for a specific Ray trial ID.

Args:
    experiment_name (str): name of the experiment.
    trial_id (str): id of the trial.

Returns:
    str: run id of the trial.\n\n#### `dict_to_list()`\n\n- **Line**: 109\n- **Arguments**: data, keys\n- **Description**: Convert a dictionary to a list of dictionaries.

Args:
    data (Dict): input dictionary.
    keys (List[str]): keys to include in the output list of dictionaries.

Returns:
    List[Dict[str, Any]]: \n\n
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
