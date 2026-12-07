import arm_position
import pose_database


def build(path):
    toolkit = arm_position.XRgonomics(str(path), arm_proper_length=12, forearm_hand_length=12, spacing=6)
    counts = pose_database.count_voxels(toolkit.conn), pose_database.count_poses(toolkit.conn)
    toolkit.conn.close()
    return counts


def test_second_request_reuses_database(tmp_path):
    path = tmp_path / 'custom.db'
    first = build(path)
    assert first[0] > 0 and first[1] > 0
    assert build(path) == first


def test_incomplete_database_is_rebuilt(tmp_path):
    path = tmp_path / 'custom.db'
    expected = build(path)
    conn = pose_database.create_connection(str(path))
    conn.execute('UPDATE arm_poses SET weighted_metrics = NULL')
    conn.commit()
    conn.close()
    assert build(path) == expected


def test_custom_database_supports_optimal_position(tmp_path):
    toolkit = arm_position.XRgonomics(
        str(tmp_path / 'custom.db'), arm_proper_length=12, forearm_hand_length=12, spacing=6
    )
    corners = [[x, y, z] for x in (-30.0, 30.0) for y in (-30.0, 30.0) for z in (-30.0, 30.0)]
    assert len(toolkit.optimal_position_in_polygon([c for corner in corners for c in corner])['pos']) == 4
    toolkit.conn.close()
