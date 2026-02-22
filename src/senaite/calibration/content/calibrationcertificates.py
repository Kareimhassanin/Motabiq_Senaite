# -*- coding: utf-8 -*-
"""CalibrationCertificates container."""
from plone.dexterity.content import Container
from plone.supermodel import model
from senaite.calibration.interfaces import ICalibrationCertificates
from zope.interface import implementer


class ICalibrationCertificatesSchema(model.Schema):
    """Schema for CalibrationCertificates container."""


@implementer(ICalibrationCertificates, ICalibrationCertificatesSchema)
class CalibrationCertificates(Container):
    """Container for CalibrationCertificate records."""
