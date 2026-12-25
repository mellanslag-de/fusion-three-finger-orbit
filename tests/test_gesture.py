"""Tests for the gesture and camera math. They need neither Fusion nor a trackpad:

    python3 -m unittest discover tests
"""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gesture import Gesture, orbit


def swipe(fingers, dx=0.01, dy=0.0, start=0.0, gesture=None):
    gesture = gesture or Gesture()
    for i in range(30):
        gesture.frame([(k, 0.3 + 0.1*k + dx*i, 0.4 + dy*i) for k in range(fingers)],
                      start + i*0.01)
    return gesture.take()


class GestureTest(unittest.TestCase):
    def test_three_fingers_move(self):
        dx, dy = swipe(3)
        self.assertGreater(dx, 0.2)
        self.assertAlmostEqual(dy, 0)

    def test_other_finger_counts_are_ignored(self):
        for fingers in (1, 2, 4, 5):
            with self.subTest(fingers=fingers):
                self.assertEqual(swipe(fingers), (0, 0))

    def test_resting_fingers_do_nothing(self):
        self.assertEqual(swipe(3, dx=0), (0, 0))

    def test_blocked_after_four_fingers_until_all_lifted(self):
        gesture = Gesture()
        swipe(4, gesture=gesture)
        self.assertEqual(swipe(3, start=1, gesture=gesture), (0, 0))
        gesture.frame([], 2)
        self.assertGreater(swipe(3, start=3, gesture=gesture)[0], 0.2)


class OrbitTest(unittest.TestCase):
    EYE, TARGET, UP = (0, -10, 0), (0, 0, 0), (0, 0, 1)

    def test_fingers_right_moves_camera_left(self):
        eye, up = orbit(self.EYE, self.TARGET, self.UP, self.UP, 0.1, 0)
        self.assertLess(eye[0], 0)
        self.assertAlmostEqual(up[2], 1)

    def test_fingers_up_moves_camera_down(self):
        eye, _ = orbit(self.EYE, self.TARGET, self.UP, self.UP, 0, 0.1)
        self.assertLess(eye[2], 0)

    def test_no_drift(self):
        eye, up = (2.87, -81.9, 107.4), (-0.032, 0.793, 0.609)
        distance = math.dist(eye, self.TARGET)
        for i in range(5000):
            eye, up = orbit(eye, self.TARGET, up, self.UP, 0.013, 0.007, free=i % 2 == 0)
        self.assertAlmostEqual(math.dist(eye, self.TARGET), distance, places=6)
        self.assertAlmostEqual(sum(a*b for a, b in zip(eye, up)), 0, places=6)


if __name__ == '__main__':
    unittest.main()
