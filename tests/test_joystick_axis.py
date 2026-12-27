import runpy
import unittest
from pathlib import Path


Axis = runpy.run_path(str(
    Path(__file__).resolve().parents[1] / "unitree_sdk2py/utils/joystick.py"
))["Axis"]


class AxisTransitionTest(unittest.TestCase):
    def test_edge_after_landing_exactly_on_threshold(self):
        for direction in (-1, 1):
            with self.subTest(direction=direction):
                axis = Axis()
                axis.smooth = 0.5
                axis(direction)
                self.assertEqual(abs(axis.data), axis.threshold)
                self.assertFalse(axis.pressed)
                self.assertFalse(axis.on_pressed)
                axis(direction)
                self.assertTrue(axis.pressed)
                self.assertTrue(axis.on_pressed)
                axis(direction)
                self.assertFalse(axis.on_pressed)

    def test_release_at_threshold_occurs_only_once(self):
        axis = Axis()
        axis.smooth = 1.0
        axis(1.0)
        axis(axis.threshold)
        self.assertFalse(axis.pressed)
        self.assertTrue(axis.on_released)
        axis(0.0)
        self.assertFalse(axis.on_released)
