import os

import pytest

import arm_position


@pytest.fixture
def toolkit(monkeypatch):
    # XRgonomics() opens the bundled poses.db relative to the working directory
    monkeypatch.chdir(os.path.dirname(os.path.abspath(__file__)))
    return arm_position.XRgonomics()


@pytest.mark.parametrize('metric', arm_position.METRICS)
def test_known_metrics_are_accepted(toolkit, metric):
    constraints = [{'axis': 0, 'constraint': op, 'value': 30.0} for op in arm_position.CONSTRAINT_OPERATORS]
    assert isinstance(toolkit.get_voxels_constrained(metric, constraints), list)
    assert len(toolkit.get_voxel_poses(30.0, 0.0, 10.0, metric)) > 0


def test_sql_in_metric_is_rejected(toolkit):
    with pytest.raises(ValueError):
        toolkit.get_voxel_poses(30.0, 0.0, 10.0, '(SELECT COUNT(*) FROM sqlite_master)')
    with pytest.raises(ValueError):
        toolkit.get_voxels_constrained('rula), MIN(rula', [])


@pytest.mark.parametrize('axis, operator', [(0, '>= 1e9 OR 1=1 OR min_x >='), (3, '='), ('x', '=')])
def test_invalid_constraint_is_rejected(toolkit, axis, operator):
    with pytest.raises(ValueError):
        toolkit.get_voxels_constrained('rula', [{'axis': axis, 'constraint': operator, 'value': 1.0}])
