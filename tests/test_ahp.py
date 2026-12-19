"""Unit tests (no network): AHP maths and scoring invariants.
Run: python tests/test_ahp.py  (or pytest tests/)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from ahp import consistency, eigenvector_weights, geometric_mean_weights
from published_data import PAIRWISE_MATRIX, PUBLISHED_WEIGHTS_PCT


def test_perfectly_consistent_matrix():
    w_true = np.array([0.5, 0.3, 0.2])
    m = w_true[:, None] / w_true[None, :]
    w, lam = eigenvector_weights(m)
    assert np.allclose(w, w_true, atol=1e-8)
    assert abs(lam - 3) < 1e-8
    _, _, cr = consistency(m, w)
    assert abs(cr) < 1e-8


def test_published_weights_sum():
    assert abs(sum(PUBLISHED_WEIGHTS_PCT) - 100.03) < 0.01


def test_matrix_shape_and_diagonal():
    m = np.array(PAIRWISE_MATRIX, dtype=float)
    assert m.shape == (11, 11)
    assert np.allclose(np.diag(m), 1.0)
    w = geometric_mean_weights(m)
    assert abs(w.sum() - 1.0) < 1e-9
    # Solar radiation (index 6) is the top criterion either way.
    assert int(np.argmax(w)) == 6


if __name__ == "__main__":
    test_perfectly_consistent_matrix()
    test_published_weights_sum()
    test_matrix_shape_and_diagonal()
    print("All tests passed.")
