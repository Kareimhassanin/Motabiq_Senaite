# -*- coding: utf-8 -*-
#
# senaite.calibration interfaces
#
from plone.theme.interfaces import IDefaultPloneLayer
from zope.interface import Interface


class ISenaiteCalibrationLayer(IDefaultPloneLayer):
    """Browser layer for senaite.calibration."""


# ── Content Type Marker Interfaces ──────────────────────────────────────────

class IClientInstruments(Interface):
    """Marker for the ClientInstruments container."""


class IClientInstrument(Interface):
    """Marker for a ClientInstrument item."""


class ICalibrationOrders(Interface):
    """Marker for the CalibrationOrders container."""


class ICalibrationOrder(Interface):
    """Marker for a CalibrationOrder item."""


class ICalibrationResult(Interface):
    """Marker for a CalibrationResult measurement row."""


class ICalibrationCertificates(Interface):
    """Marker for the CalibrationCertificates container."""


class ICalibrationCertificate(Interface):
    """Marker for a CalibrationCertificate item."""


class IMeasurementStandards(Interface):
    """Marker for the MeasurementStandards container."""


class IMeasurementStandard(Interface):
    """Marker for a MeasurementStandard item."""
