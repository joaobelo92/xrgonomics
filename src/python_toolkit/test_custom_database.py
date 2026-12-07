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


def test_interrupted_database_is_rebuilt(tmp_path):
    path = tmp_path / 'custom.db'
    expected = build(path)
    conn = pose_database.create_connection(str(path))
    conn.execute('UPDATE arm_poses SET rula = NULL')
    conn.commit()
    conn.close()
    assert build(path) == expected
