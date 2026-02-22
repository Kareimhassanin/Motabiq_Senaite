# -*- coding: utf-8 -*-
"""
Unit tests for senaite.calibration.calculations

Run with: python -m pytest tests/test_calculations.py -v
or:        python tests/test_calculations.py
"""
import math
import sys
import os

# Allow running without a Zope/Plone environment
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from senaite.calibration.calculations import (
    calculate_type_a_uncertainty,
    calculate_type_b_uncertainty_resolution,
    calculate_type_b_uncertainty_certificate,
    calculate_combined_uncertainty,
    calculate_expanded_uncertainty,
    calculate_en_number,
    compute_uncertainty_budget,
)

try:
    import unittest2 as unittest
except ImportError:
    import unittest


class TestTypeAUncertainty(unittest.TestCase):

    def test_zero_readings(self):
        """Single reading – no spread, u_A must be 0."""
        self.assertEqual(calculate_type_a_uncertainty([23.1]), 0.0)

    def test_empty_readings(self):
        """Empty list – u_A must be 0."""
        self.assertEqual(calculate_type_a_uncertainty([]), 0.0)

    def test_identical_readings(self):
        """All identical readings – standard deviation is 0."""
        self.assertAlmostEqual(
            calculate_type_a_uncertainty([25.0, 25.0, 25.0, 25.0]), 0.0
        )

    def test_known_value(self):
        """
        Readings: [100.1, 100.2, 100.0, 100.3, 100.1]
        Mean = 100.14
        Variance = [(0.1^2 + 0.06^2 + 0.14^2 + 0.16^2 + 0.04^2)] / 4 ≈ ...
        Let's compute explicitly.
        """
        readings = [100.1, 100.2, 100.0, 100.3, 100.1]
        n = 5
        mean = sum(readings) / n  # 100.14
        variance = sum((x - mean) ** 2 for x in readings) / (n - 1)
        s = math.sqrt(variance)
        expected = s / math.sqrt(n)
        result = calculate_type_a_uncertainty(readings)
        self.assertAlmostEqual(result, expected, places=8)


class TestTypeBUncertaintyResolution(unittest.TestCase):

    def test_temperature_sensor_resolution(self):
        """
        Resolution = 0.1 °C
        u_res = 0.1 / (2 * sqrt(3)) ≈ 0.02887 °C
        """
        result = calculate_type_b_uncertainty_resolution(0.1)
        expected = 0.1 / (2.0 * math.sqrt(3.0))
        self.assertAlmostEqual(result, expected, places=5)

    def test_zero_resolution(self):
        """Zero resolution means no contribution."""
        self.assertEqual(calculate_type_b_uncertainty_resolution(0), 0.0)

    def test_none_resolution(self):
        """None resolution – should return 0."""
        self.assertEqual(calculate_type_b_uncertainty_resolution(None), 0.0)

    def test_pressure_gauge_resolution(self):
        """
        Resolution = 0.01 bar
        u_res = 0.01 / (2 * sqrt(3))
        """
        result = calculate_type_b_uncertainty_resolution(0.01)
        expected = 0.01 / (2.0 * math.sqrt(3.0))
        self.assertAlmostEqual(result, expected, places=7)


class TestTypeBUncertaintyCertificate(unittest.TestCase):

    def test_standard_k2(self):
        """
        U = 0.05 °C, k = 2 → u = 0.025 °C
        """
        result = calculate_type_b_uncertainty_certificate(0.05, 2.0)
        self.assertAlmostEqual(result, 0.025, places=6)

    def test_standard_k3(self):
        """
        U = 0.09 °C, k = 3 → u = 0.03 °C
        """
        result = calculate_type_b_uncertainty_certificate(0.09, 3.0)
        self.assertAlmostEqual(result, 0.03, places=6)

    def test_zero_uncertainty(self):
        self.assertEqual(calculate_type_b_uncertainty_certificate(0, 2.0), 0.0)


class TestCombinedUncertainty(unittest.TestCase):

    def test_single_component(self):
        """u_c = sqrt(0.03^2) = 0.03"""
        result = calculate_combined_uncertainty(0.03)
        self.assertAlmostEqual(result, 0.03, places=6)

    def test_multiple_components(self):
        """
        u_A = 0.01, u_res = 0.02887, u_ref = 0.025
        u_c = sqrt(0.01^2 + 0.02887^2 + 0.025^2)
        """
        u_a = 0.01
        u_res = 0.02887
        u_ref = 0.025
        expected = math.sqrt(u_a**2 + u_res**2 + u_ref**2)
        result = calculate_combined_uncertainty(u_a, u_res, u_ref)
        self.assertAlmostEqual(result, expected, places=6)

    def test_with_none_components(self):
        """None components should be ignored."""
        result = calculate_combined_uncertainty(0.03, None, 0.04)
        expected = math.sqrt(0.03**2 + 0.04**2)
        self.assertAlmostEqual(result, expected, places=6)


class TestExpandedUncertainty(unittest.TestCase):

    def test_k2(self):
        """U = 2 * 0.025 = 0.05"""
        result = calculate_expanded_uncertainty(0.025, k=2.0)
        self.assertAlmostEqual(result, 0.05, places=6)

    def test_k3(self):
        """U = 3 * 0.025 = 0.075"""
        result = calculate_expanded_uncertainty(0.025, k=3.0)
        self.assertAlmostEqual(result, 0.075, places=6)


class TestEnNumber(unittest.TestCase):

    def test_satisfactory(self):
        """
        error = 0.02, U_lab = 0.05, U_ref = 0.04
        En = 0.02 / sqrt(0.05^2 + 0.04^2) ≈ 0.0200 / 0.0640 ≈ 0.3123
        |En| < 1 → satisfactory
        """
        result = calculate_en_number(0.02, 0.05, 0.04)
        expected = 0.02 / math.sqrt(0.05**2 + 0.04**2)
        self.assertAlmostEqual(result, expected, places=4)
        self.assertLessEqual(abs(result), 1.0)

    def test_unsatisfactory(self):
        """
        Large error relative to combined uncertainty → |En| > 1.
        """
        result = calculate_en_number(0.10, 0.03, 0.04)
        self.assertGreater(abs(result), 1.0)

    def test_zero_denominator(self):
        """Returns None when both uncertainties are zero."""
        result = calculate_en_number(0.05, 0.0, 0.0)
        self.assertIsNone(result)


class TestFullBudget(unittest.TestCase):
    """Integration test – full uncertainty budget via compute_uncertainty_budget."""

    def test_temperature_calibration_point(self):
        """
        A typical temperature calibration point at 100 °C:
        - Reference standard resolution 0.01 °C, U=0.05 °C, k=2
        - UUT resolution 0.1 °C, reading 100.12 °C vs reference 100.08 °C
        - MPE = ±0.5 °C → should PASS
        """
        budget = compute_uncertainty_budget(
            uut_reading=100.12,
            reference_reading=100.08,
            resolution=0.1,
            repeated_readings=[100.11, 100.12, 100.13, 100.12, 100.11],
            u_reference_expanded=0.05,
            k_reference=2.0,
            max_permissible_error=0.5,
            coverage_factor_k=2.0,
        )
        self.assertAlmostEqual(budget["error"], 0.04, places=4)
        self.assertAlmostEqual(budget["correction"], -0.04, places=4)
        self.assertGreater(budget["u_combined"], 0)
        self.assertGreater(budget["u_expanded"], 0)
        self.assertTrue(budget["within_mpe"])
        self.assertEqual(budget["pass_fail"], u"Pass")

    def test_pressure_calibration_fail(self):
        """
        A pressure calibration point where error exceeds MPE → FAIL.
        """
        budget = compute_uncertainty_budget(
            uut_reading=105.8,
            reference_reading=100.0,
            resolution=0.5,
            u_reference_expanded=0.2,
            k_reference=2.0,
            max_permissible_error=3.0,   # ±3 kPa
            coverage_factor_k=2.0,
        )
        self.assertAlmostEqual(budget["error"], 5.8, places=4)
        self.assertFalse(budget["within_mpe"])
        self.assertEqual(budget["pass_fail"], u"Fail")


if __name__ == "__main__":
    unittest.main()
