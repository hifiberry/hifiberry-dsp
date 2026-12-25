import unittest

from .biquad import Biquad


class TestBiquadCreateFilter(unittest.TestCase):

    def assert_same_filter(self, bq1, bq2):
        for name in ("a0", "a1", "a2", "b0", "b1", "b2"):
            self.assertAlmostEqual(getattr(bq1, name), getattr(bq2, name))

    def test_shelf_default_q(self):
        self.assert_same_filter(
            Biquad.create_filter("ls:200Hz:3dB", 48000),
            Biquad.low_shelf(200, 0.707, 3, 48000))
        self.assert_same_filter(
            Biquad.create_filter("hs:8000Hz:-2dB", 48000),
            Biquad.high_shelf(8000, 0.707, -2, 48000))

    def test_shelf_with_q(self):
        self.assert_same_filter(
            Biquad.create_filter("ls:200Hz:3dB:0.5", 48000),
            Biquad.low_shelf(200, 0.5, 3, 48000))
        self.assert_same_filter(
            Biquad.create_filter("hs:8000Hz:-2dB:0.9", 48000),
            Biquad.high_shelf(8000, 0.9, -2, 48000))


if __name__ == "__main__":
    unittest.main()
