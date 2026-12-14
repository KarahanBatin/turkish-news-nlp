from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
from src.ml_pipeline import (
    _label_binary_from_scores,
    _main_binary_from_scores,
    turkish_lower,
)


def test_turkish_lower():
    assert turkish_lower("İSTANBUL IŞIK") == "istanbul ışık"


def test_main_fallback_and_limit():
    scores = np.array([[-1.0, -0.5, -2.0], [0.1, 0.2, 0.3]])
    pred = _main_binary_from_scores(scores)
    assert pred[0].tolist() == [0, 1, 0]
    assert pred[1].sum() == 2
    assert pred[1, 1] == 1 and pred[1, 2] == 1


def test_labels_fallback_and_limit():
    scores = np.array([[-1.0, -0.2, -3.0, -4.0, -5.0], [1, 2, 3, 4, 5]], dtype=float)
    pred = _label_binary_from_scores(scores)
    assert pred[0].tolist() == [0, 1, 0, 0, 0]
    assert pred[1].sum() == 4
    assert pred[1, 0] == 0
