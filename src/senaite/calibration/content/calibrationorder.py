# -*- coding: utf-8 -*-
#
# CalibrationOrder content type for senaite.calibration
#
# The main calibration job document; analogous to AnalysisRequest in testing.
#
from AccessControl import ClassSecurityInfo
from Products.CMFCore import permissions
from plone.dexterity.content import Container
from plone.supermodel import model
from senaite.calibration import senaiteMessageFactory as _
from senaite.calibration.interfaces import ICalibrationOrder
from zope import schema
from zope.interface import implementer


class ICalibrationOrderSchema(model.Schema):
    """Schema for a Calibration Order."""

    # ── Client & Traceability ─────────────────────────────────────────────────
    model.fieldset(
        "identification",
        label=_(u"Identification"),
        fields=[
            "client_name", "order_number", "purchase_order_ref",
            "date_received", "date_calibrated",
        ],
    )

    client_name = schema.TextLine(
        title=_(u"Client"),
        description=_(u"Name of the client submitting instruments for calibration."),
        required=True,
    )

    order_number = schema.TextLine(
        title=_(u"Calibration Order Number"),
        description=_(u"Internal reference number. Auto-generated if left blank."),
        required=False,
    )

    purchase_order_ref = schema.TextLine(
        title=_(u"Client Purchase Order Reference"),
        required=False,
    )

    date_received = schema.Datetime(
        title=_(u"Date Received"),
        description=_(u"Date and time the instruments were received in the laboratory."),
        required=True,
    )

    date_calibrated = schema.Datetime(
        title=_(u"Date Calibrated"),
        description=_(u"Date calibration measurements were performed."),
        required=False,
    )

    # ── Method & Standards ───────────────────────────────────────────────────
    model.fieldset(
        "method",
        label=_(u"Method & Standards"),
        fields=[
            "calibration_method", "calibration_procedure_ref",
            "reference_standard_name", "reference_standard_cert",
            "reference_standard_traceability",
        ],
    )

    calibration_method = schema.TextLine(
        title=_(u"Calibration Method"),
        description=_(u"Name or title of the calibration method applied."),
        required=False,
    )

    calibration_procedure_ref = schema.TextLine(
        title=_(u"Procedure Reference (SOP / ISO)"),
        description=_(u"Document number of the calibration procedure (e.g. SOP-CAL-001)."),
        required=False,
    )

    reference_standard_name = schema.TextLine(
        title=_(u"Reference Standard Name"),
        description=_(u"Name and ID of the primary reference standard used."),
        required=False,
    )

    reference_standard_cert = schema.TextLine(
        title=_(u"Reference Standard Certificate No."),
        required=False,
    )

    reference_standard_traceability = schema.Text(
        title=_(u"Traceability Statement"),
        description=_(
            u"Statement describing the unbroken chain of comparisons to "
            u"national / international measurement standards (SI)."
        ),
        required=False,
    )

    # ── Environmental Conditions ─────────────────────────────────────────────
    model.fieldset(
        "environment",
        label=_(u"Environmental Conditions"),
        fields=[
            "temperature_start", "temperature_end", "temperature_unit",
            "humidity_start", "humidity_end",
            "pressure_ambient",
        ],
    )

    temperature_start = schema.Float(
        title=_(u"Temperature at Start (°C)"),
        required=False,
    )

    temperature_end = schema.Float(
        title=_(u"Temperature at End (°C)"),
        required=False,
    )

    temperature_unit = schema.TextLine(
        title=_(u"Temperature Unit"),
        default=u"°C",
        required=False,
    )

    humidity_start = schema.Float(
        title=_(u"Relative Humidity at Start (%)"),
        required=False,
    )

    humidity_end = schema.Float(
        title=_(u"Relative Humidity at End (%)"),
        required=False,
    )

    pressure_ambient = schema.Float(
        title=_(u"Atmospheric Pressure (hPa)"),
        required=False,
    )

    # ── Personnel ────────────────────────────────────────────────────────────
    model.fieldset(
        "personnel",
        label=_(u"Personnel"),
        fields=["technician_name", "reviewer_name", "authorised_signatory"],
    )

    technician_name = schema.TextLine(
        title=_(u"Technician"),
        description=_(u"Name of the person who performed the calibration."),
        required=False,
    )

    reviewer_name = schema.TextLine(
        title=_(u"Reviewer"),
        description=_(u"Name of the person who reviewed the results."),
        required=False,
    )

    authorised_signatory = schema.TextLine(
        title=_(u"Authorised Signatory"),
        description=_(u"Name and title of the signatory on the calibration certificate."),
        required=False,
    )

    # ── General ──────────────────────────────────────────────────────────────
    remarks = schema.Text(
        title=_(u"Remarks"),
        required=False,
    )


@implementer(ICalibrationOrder, ICalibrationOrderSchema)
class CalibrationOrder(Container):
    """
    A Calibration Order groups one or more CalibrationResult measurements
    for one or more instruments belonging to a single client.
    When approved, it produces a CalibrationCertificate.
    """

    security = ClassSecurityInfo()

    @security.protected(permissions.View)
    def getClientName(self):
        return getattr(self, "client_name", u"")

    @security.protected(permissions.View)
    def getOrderNumber(self):
        return getattr(self, "order_number", self.getId())
