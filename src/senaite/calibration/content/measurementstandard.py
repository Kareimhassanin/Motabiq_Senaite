# -*- coding: utf-8 -*-
#
# MeasurementStandard content type for senaite.calibration
#
# Tracks reference standards (calibrators) used in the lab.
# Provides traceability information and due-date management.
#
from AccessControl import ClassSecurityInfo
from Products.CMFCore import permissions
from plone.dexterity.content import Item
from plone.supermodel import model
from senaite.calibration import senaiteMessageFactory as _
from senaite.calibration.interfaces import IMeasurementStandard
from zope import schema
from zope.interface import implementer


class IMeasurementStandardSchema(model.Schema):
    """Schema for a Measurement Standard (reference instrument)."""

    # ── Identification ────────────────────────────────────────────────────────
    model.fieldset(
        "identification",
        label=_(u"Identification"),
        fields=[
            "standard_id", "make", "model_name",
            "serial_number", "asset_id", "instrument_type",
        ],
    )

    standard_id = schema.TextLine(
        title=_(u"Standard ID"),
        description=_(u"Lab's own identifier for this standard (e.g. STD-TEMP-001)."),
        required=True,
    )

    make = schema.TextLine(
        title=_(u"Make / Manufacturer"),
        required=True,
    )

    model_name = schema.TextLine(
        title=_(u"Model"),
        required=True,
    )

    serial_number = schema.TextLine(
        title=_(u"Serial Number"),
        required=True,
    )

    asset_id = schema.TextLine(
        title=_(u"Asset Tag"),
        required=False,
    )

    instrument_type = schema.TextLine(
        title=_(u"Measurand / Type"),
        description=_(u"e.g. Temperature, Pressure, Electrical Resistance …"),
        required=False,
    )

    # ── Calibration Status ────────────────────────────────────────────────────
    model.fieldset(
        "calibration",
        label=_(u"Calibration Status"),
        fields=[
            "calibration_date", "calibration_due_date",
            "certificate_number", "calibrating_laboratory",
            "accreditation_number",
        ],
    )

    calibration_date = schema.Date(
        title=_(u"Date of Calibration"),
        description=_(u"Date the standard was last calibrated."),
        required=True,
    )

    calibration_due_date = schema.Date(
        title=_(u"Next Calibration Due"),
        description=_(
            u"Date by which the standard must be re-calibrated. "
            u"The system will raise an alert when this date is approached."
        ),
        required=True,
    )

    certificate_number = schema.TextLine(
        title=_(u"External Certificate Number"),
        description=_(u"Certificate number from the calibrating laboratory."),
        required=False,
    )

    calibrating_laboratory = schema.TextLine(
        title=_(u"Calibrating Laboratory"),
        description=_(u"Name of the accredited lab that calibrated this standard."),
        required=False,
    )

    accreditation_number = schema.TextLine(
        title=_(u"Calibrating Lab Accreditation Number"),
        required=False,
    )

    # ── Uncertainty ───────────────────────────────────────────────────────────
    model.fieldset(
        "uncertainty",
        label=_(u"Uncertainty"),
        fields=[
            "unit",
            "reported_expanded_uncertainty",
            "coverage_factor_k",
            "standard_uncertainty",
            "confidence_level",
        ],
    )

    unit = schema.TextLine(
        title=_(u"Unit of Measurement"),
        description=_(u"SI unit for the reported uncertainty (e.g. °C, Pa, kg)."),
        required=False,
    )

    reported_expanded_uncertainty = schema.Float(
        title=_(u"Reported Expanded Uncertainty (U)"),
        description=_(
            u"Expanded uncertainty as reported on the standard's calibration certificate."
        ),
        required=False,
    )

    coverage_factor_k = schema.Float(
        title=_(u"Coverage Factor (k)"),
        description=_(
            u"Coverage factor k associated with the reported expanded uncertainty."
        ),
        required=False,
        default=2.0,
    )

    standard_uncertainty = schema.Float(
        title=_(u"Standard Uncertainty (u)"),
        description=_(
            u"Computed as U / k. Used as the u_reference contribution "
            u"in CalibrationResult uncertainty budgets."
        ),
        required=False,
    )

    confidence_level = schema.TextLine(
        title=_(u"Confidence Level"),
        default=u"95.45%",
        required=False,
    )

    # ── Traceability ──────────────────────────────────────────────────────────
    model.fieldset(
        "traceability",
        label=_(u"Traceability"),
        fields=["traceability_chain", "measurement_range", "resolution"],
    )

    traceability_chain = schema.Text(
        title=_(u"Traceability Chain"),
        description=_(
            u"Description of the unbroken chain of calibrations leading from "
            u"this standard to a national/international measurement standard (SI)."
        ),
        required=False,
    )

    measurement_range = schema.TextLine(
        title=_(u"Measurement Range"),
        description=_(u"e.g. '-20 °C to 200 °C' or '0 to 700 kPa'"),
        required=False,
    )

    resolution = schema.Float(
        title=_(u"Resolution"),
        required=False,
    )

    # ── Status ────────────────────────────────────────────────────────────────
    is_active = schema.Bool(
        title=_(u"Active / Available for Use"),
        description=_(
            u"Uncheck to retire a standard that is no longer in service."
        ),
        default=True,
        required=False,
    )

    remarks = schema.Text(
        title=_(u"Remarks"),
        required=False,
    )


@implementer(IMeasurementStandard, IMeasurementStandardSchema)
class MeasurementStandard(Item):
    """
    A reference measurement standard used in the laboratory.
    Tracks calibration status, traceability chain, and uncertainty values
    that feed into the CalibrationResult uncertainty budget.
    """

    security = ClassSecurityInfo()

    @security.protected(permissions.View)
    def getStandardId(self):
        return getattr(self, "standard_id", u"")

    @security.protected(permissions.View)
    def isActive(self):
        return getattr(self, "is_active", True)

    @security.protected(permissions.View)
    def isOverdue(self):
        """Return True if the next calibration due date has passed."""
        from datetime import date
        due = getattr(self, "calibration_due_date", None)
        if due is None:
            return False
        return due < date.today()

    @security.protected(permissions.View)
    def getStandardUncertainty(self):
        """Return u = U / k, computing on the fly if not cached."""
        u = getattr(self, "standard_uncertainty", None)
        if u is None:
            U = getattr(self, "reported_expanded_uncertainty", None)
            k = getattr(self, "coverage_factor_k", 2.0) or 2.0
            if U is not None:
                u = U / k
        return u
