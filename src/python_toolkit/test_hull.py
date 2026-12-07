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
    # for an axis-aligned box, the reference is a range query on the voxel centres
    rows = toolkit.conn.execute(
        '''SELECT voxels.x, voxels.y, voxels.z, MIN(weighted_metrics)
           FROM voxels JOIN arm_poses ON arm_poses.voxel_id = voxels.id
           WHERE voxels.x BETWEEN 0 AND 60 AND voxels.y BETWEEN -40 AND 40 AND voxels.z BETWEEN -20 AND 50
           GROUP BY voxels.id'''
    ).fetchall()
    expected = min(rows, key=lambda row: row[3])
    result = toolkit.optimal_position_in_polygon(box((0, 60), (-40, 40), (-20, 50)))
    assert result['pos'] == pytest.approx(list(expected))


def test_flat_polygon_returns_no_position(toolkit):
    assert toolkit.optimal_position_in_polygon(box((0, 60), (-40, 40), (10, 10))) == {'pos': []}
