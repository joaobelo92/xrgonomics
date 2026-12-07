import numpy as np

import linalg_helpers


def test_look_at_rotation_matrix_is_a_rotation():
    eye, center, up = np.array([1.0, 0.0, 2.0]), np.array([4.0, 5.0, -1.0]), np.array([0.0, 1.0, 0.0])
    matrix = linalg_helpers.look_at_rotation_matrix(eye, center, up)
    rotation = matrix[:3, :3]
    assert np.allclose(rotation.T @ rotation, np.identity(3))
    assert np.isclose(np.linalg.det(rotation), 1)
    assert np.allclose(rotation[:, 2], linalg_helpers.normalize(center - eye))
    assert np.allclose(matrix[3], [0, 0, 0, 1]) and np.allclose(matrix[:3, 3], 0)
