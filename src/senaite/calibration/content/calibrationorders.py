# -*- coding: utf-8 -*-
"""CalibrationOrders container."""
from plone.dexterity.content import Container
from plone.supermodel import model
from senaite.calibration.interfaces import ICalibrationOrders
from zope.interface import implementer


class ICalibrationOrdersSchema(model.Schema):
    """Schema for CalibrationOrders container."""


@implementer(ICalibrationOrders, ICalibrationOrdersSchema)
class CalibrationOrders(Container):
    """Container for CalibrationOrder records."""
