# -*- coding: utf-8 -*-
"""MeasurementStandards container."""
from plone.dexterity.content import Container
from plone.supermodel import model
from senaite.calibration.interfaces import IMeasurementStandards
from zope.interface import implementer


class IMeasurementStandardsSchema(model.Schema):
    """Schema for MeasurementStandards container."""


@implementer(IMeasurementStandards, IMeasurementStandardsSchema)
class MeasurementStandards(Container):
    """Container for MeasurementStandard records."""
