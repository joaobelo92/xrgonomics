import sqlite3

import pytest

import arm_position
import pose_database


def rula_for_pose(elv_angle, shoulder_elv, elbow_flexion, end_effector_z=-5.0):
    """Run XRgonomics.compute_rula on a one-pose in-memory database."""
    toolkit = arm_position.XRgonomics.__new__(arm_position.XRgonomics)
    toolkit.conn = sqlite3.connect(':memory:')
    pose_database.create_tables(toolkit.conn)
    voxel_id = pose_database.insert_voxel(toolkit.conn, (30, 40, 0, 10, -10, 0, 35.0, 5.0, end_effector_z))
    pose_database.insert_arm_pose(toolkit.conn, (voxel_id, 0.0, 0.0, 0.0, elv_angle, shoulder_elv, 0.0, elbow_flexion))
    toolkit.compute_rula()
    return toolkit.conn.execute('SELECT rula FROM arm_poses').fetchone()[0]


@pytest.mark.parametrize('elv_angle, abducted', [(0, True), (59, True), (-59, True), (90, False), (-90, False)])
def test_upper_arm_abduction_adds_one(elv_angle, abducted):
    # upper arm 45-90 deg: 3, lower arm 60-100 deg: 1, no midline crossing: 0, wrist: 1
    assert rula_for_pose(elv_angle, shoulder_elv=50, elbow_flexion=80) == 5 + abducted


def test_no_abduction_below_30_degrees_elevation():
    # upper arm 20-45 deg: 2, lower arm: 1, wrist: 1
    assert rula_for_pose(0, shoulder_elv=25, elbow_flexion=80) == 4
