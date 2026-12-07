import os

import numpy as np
import pytest
from scipy.spatial import ConvexHull

import arm_position


def box(x, y, z):
    return np.array([[a, b, c] for a in x for b in y for c in z], dtype=float).ravel().tolist()


@pytest.fixture
def toolkit(monkeypatch):
    # XRgonomics() opens the bundled poses.db relative to the working directory
    monkeypatch.chdir(os.path.dirname(os.path.abspath(__file__)))
    return arm_position.XRgonomics()


def test_points_in_hull_includes_boundary():
    hull = ConvexHull(np.array(box((0, 1), (0, 1), (0, 1))).reshape(-1, 3))
    points = np.array([[0.5, 0.5, 0.5], [1.0, 0.5, 0.5], [0.0, 0.0, 0.0], [1.01, 0.5, 0.5], [-0.5, 0.5, 0.5]])
    assert arm_position.points_in_hull(hull, points).tolist() == [True, True, True, False, False]
    assert arm_position.XRgonomics.point_in_polygon(hull, (0.5, 0.5, 0.5))


def test_optimal_position_in_box(toolkit):
    result = toolkit.optimal_position_in_polygon(box((0, 60), (-40, 40), (-20, 50)))
    assert result['pos'][:3] == [30.0, -4.0, -8.0]
    assert result['pos'][3] == pytest.approx(0.05376116471662164)


def test_flat_polygon_returns_no_position(toolkit):
    assert toolkit.optimal_position_in_polygon(box((0, 60), (-40, 40), (10, 10))) == {'pos': []}
