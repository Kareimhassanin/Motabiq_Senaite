# -*- coding: utf-8 -*-
#
# This file is part of SENAITE.CALIBRATION.
#
import logging
from zope.i18nmessageid import MessageFactory

# Message Factory for translations
_ = MessageFactory("senaite.calibration")
senaiteMessageFactory = _

logger = logging.getLogger("senaite.calibration")


def initialize(context):
    """Initializer called when used as a Zope 2 product."""
    logger.info("*** Initializing SENAITE CALIBRATION Package ***")
