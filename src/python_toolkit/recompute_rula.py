"""
Recompute the rula and weighted_metrics columns of poses.db in place with the current compute_rula.
weighted_metrics depends on rula, so both are rewritten. Run from src/python_toolkit: python recompute_rula.py
"""
import arm_position

if __name__ == '__main__':
    toolkit = arm_position.XRgonomics()
    toolkit.compute_rula()
    toolkit.compute_weigthed_metrics()
    toolkit.conn.close()
