"""Tests for games/Blackjack-21/suits.py get_heart_points.

Preconditions verified from source:
- Source line 5 establishes global cache anchor: SUIT_CACHE = {}
- Source line 9 establishes point accumulator anchor: points = []
"""

import os
import sys
import math
import unittest

# Import suits module from hyphenated path games/Blackjack-21
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODULE_DIR = os.path.join(BASE_DIR, "games", "Blackjack-21")
if MODULE_DIR not in sys.path:
    sys.path.insert(0, MODULE_DIR)

import suits


def _calculate_expected_heart_points(cx, cy, scale, invert=False):
    """Independently calculate expected parametric heart coordinates."""
    expected = []
    for i in range(360):
        t = math.radians(i)
        x = 16 * (math.sin(t) ** 3)
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        if invert:
            expected.append((cx + x * scale, cy + y * scale))
        else:
            expected.append((cx + x * scale, cy - y * scale))
    return expected


class TestGetHeartPoints(unittest.TestCase):
    def test_preconditions_and_data_anchors(self):
        """Check source lines establishing preconditions: line 5 SUIT_CACHE, line 9 points."""
        self.assertIsInstance(suits.SUIT_CACHE, dict)
        self.assertEqual(suits.SUIT_CACHE, {})

    def test_smallest_valid_input(self):
        """Smallest valid input: cx=0, cy=0, scale=0, invert=False.
        
        At scale=0, x * scale and y * scale are 0.0, producing (0.0, 0.0) for all 360 points.
        """
        pts = suits.get_heart_points(0, 0, 0, invert=False)
        self.assertEqual(len(pts), 360)
        expected_smallest = [(0.0, 0.0)] * 360
        self.assertEqual(pts, expected_smallest)

    def test_ordinary_input_standard(self):
        """Ordinary input: cx=100, cy=100, scale=1, invert=False.
        
        Checks cardinal angles with explicit literal expected coordinates.
        """
        pts = suits.get_heart_points(100, 100, 1, invert=False)
        self.assertEqual(len(pts), 360)
        
        # Explicit literal checks for cardinal angles
        self.assertAlmostEqual(pts[0][0], 100.0, places=5)
        self.assertAlmostEqual(pts[0][1], 95.0, places=5)
        
        self.assertAlmostEqual(pts[90][0], 116.0, places=5)
        self.assertAlmostEqual(pts[90][1], 96.0, places=5)
        
        self.assertAlmostEqual(pts[180][0], 100.0, places=5)
        self.assertAlmostEqual(pts[180][1], 117.0, places=5)
        
        self.assertAlmostEqual(pts[270][0], 84.0, places=5)
        self.assertAlmostEqual(pts[270][1], 96.0, places=5)
        
        # Check all 360 points against independent calculation
        expected = _calculate_expected_heart_points(100, 100, 1, invert=False)
        self.assertEqual(pts, expected)

    def test_ordinary_input_inverted(self):
        """Ordinary input inverted: cx=100, cy=100, scale=1, invert=True."""
        pts = suits.get_heart_points(100, 100, 1, invert=True)
        self.assertEqual(len(pts), 360)
        
        # Inverted flip: cy + y * scale
        self.assertAlmostEqual(pts[0][0], 100.0, places=5)
        self.assertAlmostEqual(pts[0][1], 105.0, places=5)
        
        self.assertAlmostEqual(pts[180][0], 100.0, places=5)
        self.assertAlmostEqual(pts[180][1], 83.0, places=5)
        
        expected = _calculate_expected_heart_points(100, 100, 1, invert=True)
        self.assertEqual(pts, expected)


if __name__ == "__main__":
    unittest.main()
