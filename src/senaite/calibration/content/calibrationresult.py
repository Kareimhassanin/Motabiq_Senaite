# -*- coding: utf-8 -*-
#
# CalibrationResult content type for senaite.calibration
#
# Represents one measurement point in a calibration run.
# Uncertainty values are auto-calculated by a subscriber on object save.
#
from AccessControl import ClassSecurityInfo
from Products.CMFCore import permissions
from plone.dexterity.content import Item
from plone.supermodel import model
from senaite.calibration import senaiteMessageFactory as _
from senaite.calibration.interfaces import ICalibrationResult
from zope import schema
from zope.interface import implementer


PASS_FAIL_VALUES = [u"Pass", u"Fail", u"Undetermined"]


class ICalibrationResultSchema(model.Schema):
    """Schema for a CalibrationResult measurement row."""

    # ── Reference Information ────────────────────────────────────────────────
    model.fieldset(
        "measurements",
        label=_(u"Measurements"),
        fields=[
            "nominal_value", "unit",
            "reference_reading", "uut_reading",
            "error", "correction",
        ],
    )

    nominal_value = schema.Float(
        title=_(u"Nominal / Set Point"),
        description=_(u"The target value at which the instrument is being calibrated."),
        required=True,
    )

    unit = schema.TextLine(
        title=_(u"Unit"),
        description=_(u"Unit of measurement for this row (e.g. °C, bar)."),
        required=True,
    )

    reference_reading = schema.Float(
        title=_(u"Reference Standard Reading"),
        description=_(u"Reading from the traceable reference standard."),
        required=True,
    )

    uut_reading = schema.Float(
        title=_(u"Unit Under Test (UUT) Reading"),
        description=_(u"Reading from the instrument being calibrated."),
        required=True,
    )

    error = schema.Float(
        title=_(u"Error (UUT − Reference)"),
        description=_(u"Computed automatically: UUT reading minus Reference reading."),
        required=False,
        readonly=False,
    )

    correction = schema.Float(
        title=_(u"Correction (Reference − UUT)"),
        description=_(u"Computed automatically: negative of the error."),
        required=False,
        readonly=False,
    )

    # ── Repeated Readings for Type A Uncertainty ─────────────────────────────
    model.fieldset(
        "repeated_readings",
        label=_(u"Repeated Readings (Type A)"),
        fields=[
            "repeated_readings_csv",
            "u_type_a",
        ],
    )

    repeated_readings_csv = schema.Text(
        title=_(u"Repeated Readings"),
        description=_(
            u"Enter repeated readings at this calibration point, "
            u"separated by commas or newlines. Used to compute Type A uncertainty."
        ),
        required=False,
    )

    u_type_a = schema.Float(
        title=_(u"Type A Uncertainty (u_A)"),
        description=_(
            u"Standard uncertainty from repeated readings: s / √n. "
            u"Computed automatically from repeated readings above."
        ),
        required=False,
    )

    # ── Uncertainty Budget ───────────────────────────────────────────────────
    model.fieldset(
        "uncertainty",
        label=_(u"Uncertainty Budget"),
        fields=[
            "u_reference", "coverage_factor_reference",
            "u_resolution",
            "u_combined", "coverage_factor_k", "u_expanded",
            "confidence_level",
        ],
    )

    u_reference = schema.Float(
        title=_(u"Reference Standard Uncertainty (u_ref)"),
        description=_(
            u"Standard uncertainty contribution from the reference standard. "
            u"= Reported expanded uncertainty / k (from the standard's certificate)."
        ),
        required=False,
    )

    coverage_factor_reference = schema.Float(
        title=_(u"Reference Certificate Coverage Factor (k_ref)"),
        description=_(u"Coverage factor k stated on the reference standard's certificate."),
        required=False,
        default=2.0,
    )

    u_resolution = schema.Float(
        title=_(u"Resolution Uncertainty (u_res)"),
        description=_(
            u"Type B uncertainty from instrument resolution: resolution / (2√3). "
            u"Computed automatically."
        ),
        required=False,
    )

    u_combined = schema.Float(
        title=_(u"Combined Standard Uncertainty (u_c)"),
        description=_(
            u"Root-sum-of-squares of all uncertainty components: "
            u"u_c = √(u_A² + u_ref² + u_res²). Computed automatically."
        ),
        required=False,
    )

    coverage_factor_k = schema.Float(
        title=_(u"Coverage Factor (k)"),
        description=_(
            u"Coverage factor for expanded uncertainty. "
            u"k=2 corresponds to ~95.45% confidence (normal distribution)."
        ),
        required=False,
        default=2.0,
    )

    u_expanded = schema.Float(
        title=_(u"Expanded Uncertainty (U)"),
        description=_(
            u"U = k × u_c. Computed automatically."
        ),
        required=False,
    )

    confidence_level = schema.TextLine(
        title=_(u"Confidence Level"),
        description=_(u"Confidence level associated with k (e.g. '95.45%' for k=2)."),
        default=u"95.45%",
        required=False,
    )

    # ── Pass / Fail ──────────────────────────────────────────────────────────
    model.fieldset(
        "passfail",
        label=_(u"Conformance"),
        fields=["max_permissible_error", "within_mpe", "pass_fail", "en_number"],
    )

    max_permissible_error = schema.Float(
        title=_(u"Maximum Permissible Error (MPE)"),
        description=_(
            u"The MPE for this calibration point (copied from the ClientInstrument). "
            u"Pass if |error| ≤ MPE."
        ),
        required=False,
    )

    within_mpe = schema.Bool(
        title=_(u"Within MPE?"),
        description=_(u"True if |error| ≤ MPE. Computed automatically."),
        required=False,
    )

    pass_fail = schema.Choice(
        title=_(u"Pass / Fail"),
        description=_(u"Conformance result. Computed automatically."),
        values=PASS_FAIL_VALUES,
        default=u"Undetermined",
        required=False,
    )

    en_number = schema.Float(
        title=_(u"En Number"),
        description=_(
            u"Normalised error: En = |error| / √(U_lab² + U_ref²). "
            u"|En| ≤ 1 indicates satisfactory performance. Computed automatically."
        ),
        required=False,
    )

    # ── Remarks ──────────────────────────────────────────────────────────────
    remarks = schema.Text(
        title=_(u"Remarks"),
        required=False,
    )


@implementer(ICalibrationResult, ICalibrationResultSchema)
class CalibrationResult(Item):
    """
    A single measurement point within a CalibrationOrder.
    Uncertainty is auto-calculated when the object is saved.
    """

    security = ClassSecurityInfo()

    @security.protected(permissions.View)
    def getError(self):
        return getattr(self, "error", None)

    @security.protected(permissions.View)
    def getExpandedUncertainty(self):
        return getattr(self, "u_expanded", None)

    @security.protected(permissions.View)
    def getPassFail(self):
        return getattr(self, "pass_fail", u"Undetermined")
