# -*- coding: utf-8 -*-
#
# ClientInstrument content type for senaite.calibration
#
# Represents a client-owned instrument submitted for calibration.
#
from AccessControl import ClassSecurityInfo
from Products.CMFCore import permissions
from plone.autoform import directives
from plone.dexterity.content import Item
from plone.supermodel import model
from senaite.calibration import senaiteMessageFactory as _
from senaite.calibration.interfaces import IClientInstrument
from zope import schema
from zope.interface import implementer

INSTRUMENT_TYPES = [
    (u"temperature", u"Temperature"),
    (u"pressure", u"Pressure"),
    (u"mass", u"Mass / Weight"),
    (u"electrical_voltage", u"Electrical – Voltage"),
    (u"electrical_current", u"Electrical – Current"),
    (u"electrical_resistance", u"Electrical – Resistance"),
    (u"dimensional_length", u"Dimensional – Length"),
    (u"dimensional_torque", u"Dimensional – Torque"),
    (u"flow", u"Flow"),
    (u"humidity", u"Humidity"),
    (u"force", u"Force"),
    (u"time_frequency", u"Time / Frequency"),
    (u"other", u"Other"),
]

INSTRUMENT_TYPE_KEYS = [v for v, label in INSTRUMENT_TYPES]


class IClientInstrumentSchema(model.Schema):
    """Schema for a Client Instrument."""

    # ── Client & Identification ──────────────────────────────────────────────
    model.fieldset(
        "identification",
        label=_(u"Identification"),
        fields=[
            "client_name", "client_reference", "make", "model_name",
            "serial_number", "asset_id", "location",
        ],
    )

    client_name = schema.TextLine(
        title=_(u"Client Name"),
        description=_(u"Name of the client owning this instrument."),
        required=True,
    )

    client_reference = schema.TextLine(
        title=_(u"Client Reference / ID"),
        description=_(u"Client's own internal ID for this instrument."),
        required=False,
    )

    make = schema.TextLine(
        title=_(u"Make / Manufacturer"),
        description=_(u"Instrument manufacturer name."),
        required=True,
    )

    model_name = schema.TextLine(
        title=_(u"Model"),
        description=_(u"Instrument model designation."),
        required=True,
    )

    serial_number = schema.TextLine(
        title=_(u"Serial Number"),
        required=True,
    )

    asset_id = schema.TextLine(
        title=_(u"Asset / Tag ID"),
        description=_(u"Client's asset tag or barcode."),
        required=False,
    )

    location = schema.TextLine(
        title=_(u"Location at Client Site"),
        description=_(u"Physical location where the instrument is normally used."),
        required=False,
    )

    # ── Measurement Specification ────────────────────────────────────────────
    model.fieldset(
        "specification",
        label=_(u"Specification"),
        fields=[
            "instrument_type", "unit", "measurement_range_min",
            "measurement_range_max", "resolution",
            "max_permissible_error", "mpe_unit",
        ],
    )

    instrument_type = schema.Choice(
        title=_(u"Instrument Type / Measurand"),
        description=_(u"Select the physical quantity being measured."),
        values=INSTRUMENT_TYPE_KEYS,
        required=True,
    )

    unit = schema.TextLine(
        title=_(u"Unit of Measurement"),
        description=_(u"SI unit (e.g. °C, bar, kg, V, mm)."),
        required=True,
    )

    measurement_range_min = schema.Float(
        title=_(u"Measurement Range – Minimum"),
        description=_(u"Lower bound of the instrument's measurement range."),
        required=False,
    )

    measurement_range_max = schema.Float(
        title=_(u"Measurement Range – Maximum"),
        description=_(u"Upper bound of the instrument's measurement range."),
        required=False,
    )

    resolution = schema.Float(
        title=_(u"Resolution"),
        description=_(
            u"Smallest scale division or digital step. "
            u"Used in Type B uncertainty from resolution."
        ),
        required=False,
    )

    max_permissible_error = schema.Float(
        title=_(u"Maximum Permissible Error (MPE)"),
        description=_(
            u"The largest error allowed at any point in the range. "
            u"Used for Pass/Fail determination. Enter the absolute value."
        ),
        required=True,
    )

    mpe_unit = schema.TextLine(
        title=_(u"MPE Unit"),
        description=_(u"Unit of the MPE (same as measurement unit or %)."),
        required=False,
    )

    # ── Calibration Schedule ─────────────────────────────────────────────────
    model.fieldset(
        "schedule",
        label=_(u"Calibration Schedule"),
        fields=[
            "calibration_interval_months", "last_calibration_date",
            "next_calibration_due",
        ],
    )

    calibration_interval_months = schema.Int(
        title=_(u"Calibration Interval (months)"),
        description=_(u"How often this instrument must be calibrated."),
        required=True,
        default=12,
    )

    last_calibration_date = schema.Date(
        title=_(u"Last Calibration Date"),
        description=_(u"Date of the most recent calibration. Auto-updated from issued certificates."),
        required=False,
    )

    next_calibration_due = schema.Date(
        title=_(u"Next Calibration Due"),
        description=_(u"Computed automatically: last calibration date + interval."),
        required=False,
    )

    # ── Additional Notes ─────────────────────────────────────────────────────
    remarks = schema.Text(
        title=_(u"Remarks"),
        required=False,
    )


@implementer(IClientInstrument, IClientInstrumentSchema)
class ClientInstrument(Item):
    """A client-owned instrument registered for periodic calibration."""

    security = ClassSecurityInfo()

    @security.protected(permissions.View)
    def getClientName(self):
        return self.accessor("client_name")(self)

    @security.protected(permissions.View)
    def getMake(self):
        return self.accessor("make")(self)

    @security.protected(permissions.View)
    def getSerialNumber(self):
        return self.accessor("serial_number")(self)

    @security.protected(permissions.View)
    def getMaxPermissibleError(self):
        return self.accessor("max_permissible_error")(self)

    @security.protected(permissions.View)
    def getCalibrationIntervalMonths(self):
        return self.accessor("calibration_interval_months")(self)

    @security.protected(permissions.View)
    def getNextCalibrationDue(self):
        return self.accessor("next_calibration_due")(self)

    @security.private
    def accessor(self, fieldname):
        """Helper to retrieve Dexterity field accessor."""
        from plone.dexterity.utils import iterSchemata
        from zope.schema import getFieldsInOrder
        for schema in iterSchemata(self):
            for name, field in getFieldsInOrder(schema):
                if name == fieldname:
                    return field.get
        return lambda obj: None
