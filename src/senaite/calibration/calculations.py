# -*- coding: utf-8 -*-
#
# ISO/IEC 17025 Uncertainty Calculations Engine
# ================================================
#
# This module provides pure-Python functions for uncertainty calculations
# as required by ISO/IEC 17025:2017 and JCGM 100:2008 (GUM).
#
# All functions accept plain numeric arguments and return floats.
# No Plone/Zope dependencies — fully unit-testable in isolation.
#
import math


# ── Type A Evaluation ─────────────────────────────────────────────────────────

def calculate_type_a_uncertainty(readings):
    """
    Calculate the Type A standard uncertainty from a series of repeated
    readings at a single calibration point.

    u_A = s / sqrt(n)

    where s is the experimental standard deviation of the readings:

        s = sqrt( sum((xi - x_mean)^2) / (n - 1) )

    Parameters
    ----------
    readings : list of float
        The individual repeated measurement values.

    Returns
    -------
    float
        The Type A standard uncertainty.  Returns 0.0 if fewer than 2
        readings are supplied (no spread can be computed).

    References
    ----------
    JCGM 100:2008 (GUM) §4.2
    """
    readings = [float(r) for r in readings if r is not None]
    n = len(readings)
    if n < 2:
        return 0.0

    x_mean = sum(readings) / n
    variance = sum((x - x_mean) ** 2 for x in readings) / (n - 1)
    s = math.sqrt(variance)
    return s / math.sqrt(n)


# ── Type B Evaluations ────────────────────────────────────────────────────────

def calculate_type_b_uncertainty_resolution(resolution):
    """
    Calculate the Type B standard uncertainty due to instrument resolution.

    Assumes a rectangular (uniform) probability distribution between
    ±resolution/2.

    u_res = resolution / (2 * sqrt(3))

    Parameters
    ----------
    resolution : float
        The instrument's smallest scale division or digital step.

    Returns
    -------
    float
        The Type B standard uncertainty from resolution.

    References
    ----------
    JCGM 100:2008 (GUM) §4.3.7
    """
    if not resolution:
        return 0.0
    return float(resolution) / (2.0 * math.sqrt(3.0))


def calculate_type_b_uncertainty_certificate(expanded_uncertainty, coverage_factor_k=2.0):
    """
    Calculate the Type B standard uncertainty from a calibration certificate.

    u = U / k

    Parameters
    ----------
    expanded_uncertainty : float
        The expanded uncertainty U as reported on the certificate.
    coverage_factor_k : float
        The coverage factor k stated on the certificate (default 2.0).

    Returns
    -------
    float
        The standard uncertainty u.

    References
    ----------
    JCGM 100:2008 (GUM) §4.3.6
    """
    if not expanded_uncertainty:
        return 0.0
    k = float(coverage_factor_k) if coverage_factor_k else 2.0
    return float(expanded_uncertainty) / k


# ── Combined Standard Uncertainty ─────────────────────────────────────────────

def calculate_combined_uncertainty(*u_components):
    """
    Calculate the combined standard uncertainty using root-sum-of-squares.

    u_c = sqrt( u_1^2 + u_2^2 + ... + u_n^2 )

    This assumes all input components are standard uncertainties with
    sensitivity coefficients equal to 1 (direct summation in quadrature).

    Parameters
    ----------
    *u_components : float
        Any number of standard uncertainty values.

    Returns
    -------
    float
        The combined standard uncertainty.

    References
    ----------
    JCGM 100:2008 (GUM) §5.1
    """
    return math.sqrt(sum(u ** 2 for u in u_components if u is not None))


# ── Expanded Uncertainty ──────────────────────────────────────────────────────

def calculate_expanded_uncertainty(u_combined, k=2.0):
    """
    Calculate the expanded uncertainty from the combined standard uncertainty.

    U = k * u_c

    Parameters
    ----------
    u_combined : float
        The combined standard uncertainty u_c.
    k : float
        The coverage factor. Typical values:
        - k = 2  → ~95.45% confidence (normal distribution)
        - k = 3  → ~99.73% confidence (normal distribution)
        - k = 2.576 → 99% confidence (normal distribution)

    Returns
    -------
    float
        The expanded uncertainty U.

    References
    ----------
    JCGM 100:2008 (GUM) §6.2
    """
    return float(k) * float(u_combined)


# ── En Number (Normalised Error) ──────────────────────────────────────────────

def calculate_en_number(error, u_lab_expanded, u_ref_expanded):
    """
    Calculate the En number (normalised error) for proficiency testing or
    inter-laboratory comparisons.

    En = |error| / sqrt(U_lab^2 + U_ref^2)

    Interpretation:
    - |En| <= 1  → Satisfactory (result is within the combined uncertainties)
    - |En| > 1   → Unsatisfactory

    Parameters
    ----------
    error : float
        The measured error (UUT reading - Reference reading).
    u_lab_expanded : float
        The expanded uncertainty of the laboratory under test.
    u_ref_expanded : float
        The expanded uncertainty of the reference value / standard.

    Returns
    -------
    float
        The En number.  Returns None if denominator is zero or near zero.

    References
    ----------
    ISO 13528:2015 §9.7
    ILAC-G8:09/2019
    """
    denominator = math.sqrt(u_lab_expanded ** 2 + u_ref_expanded ** 2)
    if denominator < 1e-15:
        return None
    return abs(float(error)) / denominator


# ── Full Budget Calculator ────────────────────────────────────────────────────

def compute_uncertainty_budget(
    uut_reading,
    reference_reading,
    resolution=None,
    repeated_readings=None,
    u_reference_expanded=None,
    k_reference=2.0,
    max_permissible_error=None,
    coverage_factor_k=2.0,
):
    """
    Compute the full uncertainty budget for a single calibration point.

    Returns a dictionary with all computed quantities ready to be
    stored on a CalibrationResult object.

    Parameters
    ----------
    uut_reading : float
        Unit Under Test reading.
    reference_reading : float
        Reference standard reading.
    resolution : float, optional
        Instrument resolution for Type B (resolution) calculation.
    repeated_readings : list of float, optional
        Repeated readings at this point for Type A calculation.
    u_reference_expanded : float, optional
        Expanded uncertainty from the reference standard's certificate.
    k_reference : float, optional
        Coverage factor from the reference standard's certificate (default 2.0).
    max_permissible_error : float, optional
        MPE for pass/fail evaluation.
    coverage_factor_k : float, optional
        Coverage factor for expanded uncertainty (default 2.0).

    Returns
    -------
    dict with keys:
        error, correction,
        u_type_a,
        u_resolution,
        u_reference,
        u_combined,
        u_expanded,
        within_mpe,
        pass_fail,
        en_number
    """
    error = float(uut_reading) - float(reference_reading)
    correction = -error

    # Type A
    u_a = 0.0
    if repeated_readings:
        u_a = calculate_type_a_uncertainty(repeated_readings)

    # Type B – resolution
    u_res = 0.0
    if resolution:
        u_res = calculate_type_b_uncertainty_resolution(resolution)

    # Type B – reference standard certificate
    u_ref = 0.0
    if u_reference_expanded:
        u_ref = calculate_type_b_uncertainty_certificate(
            u_reference_expanded, k_reference
        )

    # Combined
    u_c = calculate_combined_uncertainty(u_a, u_res, u_ref)

    # Expanded
    U = calculate_expanded_uncertainty(u_c, coverage_factor_k)

    # Pass / Fail
    within_mpe = None
    pass_fail = u"Undetermined"
    if max_permissible_error is not None:
        within_mpe = abs(error) <= float(max_permissible_error)
        pass_fail = u"Pass" if within_mpe else u"Fail"

    # En number (using expanded uncertainty of lab vs reference)
    en = None
    if u_reference_expanded is not None:
        en = calculate_en_number(error, U, u_reference_expanded)

    return {
        "error": round(error, 6),
        "correction": round(correction, 6),
        "u_type_a": round(u_a, 6),
        "u_resolution": round(u_res, 6),
        "u_reference": round(u_ref, 6),
        "u_combined": round(u_c, 6),
        "u_expanded": round(U, 6),
        "coverage_factor_k": float(coverage_factor_k),
        "within_mpe": within_mpe,
        "pass_fail": pass_fail,
        "en_number": round(en, 4) if en is not None else None,
    }
