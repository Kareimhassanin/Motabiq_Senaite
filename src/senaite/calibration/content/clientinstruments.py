# -*- coding: utf-8 -*-
#
# ClientInstruments container type
#
from plone.dexterity.content import Container
from plone.supermodel import model
from senaite.calibration import senaiteMessageFactory as _
from senaite.calibration.interfaces import IClientInstruments
from zope.interface import implementer


class IClientInstrumentsSchema(model.Schema):
    """Schema for ClientInstruments container."""


@implementer(IClientInstruments, IClientInstrumentsSchema)
class ClientInstruments(Container):
    """Container for ClientInstrument records."""
