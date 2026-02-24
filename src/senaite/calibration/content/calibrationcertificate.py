# -*- coding: utf-8 -*-
#
# CalibrationCertificate content type for senaite.calibration
#
# The issued certificate document, generated automatically when a
# CalibrationOrder is approved and transitioned to "issued" state.
#
from AccessControl import ClassSecurityInfo
from Products.CMFCore import permissions
from plone.dexterity.content import Item
from plone.supermodel import model
from senaite.calibration import senaiteMessageFactory as _
from senaite.calibration.interfaces import ICalibrationCertificate
from zope import schema
from zope.interface import implementer


OVERALL_RESULTS = [
    u"PASS",
    u"FAIL",
    u"PASS with Exceptions",
    u"INFORMATION ONLY",
]


class ICalibrationCertificateSchema(model.Schema):
    """Schema for a Calibration Certificate."""

    # ── Certificate Identification ────────────────────────────────────────────
    model.fieldset(
        "certificate",
        label=_(u"Certificate"),
        fields=[
            "certificate_number", "calibration_order_id",
            "issue_date", "valid_until",
        ],
    )

    certificate_number = schema.TextLine(
        title=_(u"Certificate Number"),
        description=_(u"Unique certificate number. Auto-generated on issue."),
        required=True,
    )

    calibration_order_id = schema.TextLine(
        title=_(u"Calibration Order Reference"),
        description=_(u"Reference to the source CalibrationOrder."),
        required=False,
    )

    issue_date = schema.Date(
        title=_(u"Date of Issue"),
        required=True,
    )

    valid_until = schema.Date(
        title=_(u"Valid Until / Next Calibration Due"),
        description=_(
            u"Date on which the instrument should next be calibrated. "
            u"= Issue date + calibration interval of the instrument."
        ),
        required=False,
    )

    # ── Client & Instrument ──────────────────────────────────────────────────
    model.fieldset(
        "instrument",
        label=_(u"Client & Instrument"),
        fields=[
            "client_name", "instrument_description",
            "instrument_make", "instrument_model",
            "instrument_serial", "instrument_asset_id",
        ],
    )

    client_name = schema.TextLine(
        title=_(u"Client"),
        required=False,
    )

    instrument_description = schema.TextLine(
        title=_(u"Instrument Description"),
        required=False,
    )

    instrument_make = schema.TextLine(
        title=_(u"Make"),
        required=False,
    )

    instrument_model = schema.TextLine(
        title=_(u"Model"),
        required=False,
    )

    instrument_serial = schema.TextLine(
        title=_(u"Serial Number"),
        required=False,
    )

    instrument_asset_id = schema.TextLine(
        title=_(u"Asset / Tag ID"),
        required=False,
    )

    # ── Results Summary ──────────────────────────────────────────────────────
    model.fieldset(
        "results",
        label=_(u"Results & Conformance"),
        fields=[
            "overall_result",
            "conformance_statement",
            "uncertainty_statement",
            "measurement_summary",
        ],
    )

    overall_result = schema.Choice(
        title=_(u"Overall Result"),
        description=_(
            u"PASS if all measurement points are within MPE; FAIL otherwise."
        ),
        values=OVERALL_RESULTS,
        default=u"INFORMATION ONLY",
        required=True,
    )

    conformance_statement = schema.Text(
        title=_(u"Statement of Conformance"),
        description=_(
            u"ISO/IEC 17025:2017 §7.8.2.1 – Statement of conformance with "
            u"specification. Indicate the decision rule applied (e.g. ILAC-G8)."
        ),
        required=False,
        default=(
            u"The results reported in this certificate relate only to the item(s) tested. "
            u"This certificate shall not be reproduced except in full, without written "
            u"approval of the laboratory. Conformance has been determined using the "
            u"Simple Acceptance decision rule (ILAC-G8:09/2019) where the expanded "
            u"uncertainty of measurement is taken into account."
        ),
    )

    uncertainty_statement = schema.Text(
        title=_(u"Uncertainty Statement"),
        description=_(
            u"Statement describing the expanded uncertainty, coverage factor k, "
            u"and confidence level."
        ),
        required=False,
        default=(
            u"The reported expanded uncertainty of measurement is stated as the standard "
            u"uncertainty multiplied by the coverage factor k=2, providing a level of "
            u"confidence of approximately 95.45% (normal distribution)."
        ),
    )

    measurement_summary = schema.Text(
        title=_(u"Measurement Summary"),
        description=_(
            u"Narrative summary of results (optional; the detailed table is "
            u"generated from CalibrationResult records)."
        ),
        required=False,
    )

    # ── Traceability ─────────────────────────────────────────────────────────
    model.fieldset(
        "traceability",
        label=_(u"Traceability"),
        fields=[
            "traceability_statement",
            "reference_standard_summary",
            "calibration_method",
            "environmental_conditions",
        ],
    )

    traceability_statement = schema.Text(
        title=_(u"Traceability Statement"),
        description=_(
            u"Unbroken chain of comparisons to SI units via national metrology "
            u"institute (NMI) or international measurement standard."
        ),
        required=False,
    )

    reference_standard_summary = schema.Text(
        title=_(u"Reference Standards Used"),
        required=False,
    )

    calibration_method = schema.TextLine(
        title=_(u"Calibration Method / Procedure"),
        required=False,
    )

    environmental_conditions = schema.Text(
        title=_(u"Environmental Conditions"),
        description=_(
            u"Temperature, humidity, and pressure during calibration."
        ),
        required=False,
    )

    # ── Authorisation ────────────────────────────────────────────────────────
    model.fieldset(
        "authorisation",
        label=_(u"Authorisation"),
        fields=[
            "technician_name", "reviewer_name",
            "authorised_signatory", "signatory_title",
        ],
    )

    technician_name = schema.TextLine(
        title=_(u"Performed by (Technician)"),
        required=False,
    )

    reviewer_name = schema.TextLine(
        title=_(u"Reviewed by"),
        required=False,
    )

    authorised_signatory = schema.TextLine(
        title=_(u"Authorised Signatory"),
        required=False,
    )

    signatory_title = schema.TextLine(
        title=_(u"Signatory Title / Position"),
        required=False,
    )

    # ── Laboratory Information ────────────────────────────────────────────────
    model.fieldset(
        "laboratory",
        label=_(u"Laboratory"),
        fields=[
            "laboratory_name", "accreditation_body",
            "accreditation_number", "scope_reference",
        ],
    )

    laboratory_name = schema.TextLine(
        title=_(u"Laboratory Name"),
        required=False,
    )

    accreditation_body = schema.TextLine(
        title=_(u"Accreditation Body"),
        description=_(u"e.g. UKAS, DAkkS, SASO, EGAC …"),
        required=False,
    )

    accreditation_number = schema.TextLine(
        title=_(u"Accreditation Number"),
        required=False,
    )

    scope_reference = schema.TextLine(
        title=_(u"Scope of Accreditation Reference"),
        required=False,
    )


@implementer(ICalibrationCertificate, ICalibrationCertificateSchema)
class CalibrationCertificate(Item):
    """
    An issued ISO/IEC 17025 calibration certificate.
    Created automatically when a CalibrationOrder is issued.
    """

    security = ClassSecurityInfo()

    @security.protected(permissions.View)
    def getCertificateNumber(self):
        return getattr(self, "certificate_number", u"")

    @security.protected(permissions.View)
    def getOverallResult(self):
        return getattr(self, "overall_result", u"INFORMATION ONLY")
