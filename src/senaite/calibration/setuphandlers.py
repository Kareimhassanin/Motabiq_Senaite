# -*- coding: utf-8 -*-
#
# Setup handlers for senaite.calibration
#
import logging

from Products.CMFPlone.utils import _createObjectByType
from senaite.calibration import logger


class HiddenProfiles(object):
    """Utility to hide unneeded profiles from the add-on listing."""

    def __init__(self, context):
        pass


def pre_install(portal_setup):
    """Pre-install handler called before profile is applied."""
    logger.info("*** Pre-installing SENAITE CALIBRATION ***")


def post_install(portal_setup):
    """Post-install handler called after profile is applied."""
    logger.info("*** Post-installing SENAITE CALIBRATION ***")
    portal = portal_setup.getSite()
    setup_calibration_folder(portal)


def install(portal_setup):
    """Dedicated setup step called after typeinfo is loaded."""
    logger.info("*** Running SENAITE CALIBRATION Setup Handler ***")
    portal = portal_setup.getSite()
    setup_calibration_folder(portal)


def setup_calibration_folder(portal):
    """Create top-level 'calibration' folder in the LIMS portal if needed."""
    if "calibration" not in portal.objectIds():
        try:
            _createObjectByType("CalibrationSetup", portal, "calibration")
            portal.calibration.title = u"Calibration"
            portal.calibration.reindexObject()
            logger.info("Created 'calibration' folder in portal.")
        except Exception as e:
            logger.warning("Could not create calibration folder: %s" % str(e))


def uninstall(portal_setup):
    """Uninstall handler."""
    logger.info("*** Uninstalling SENAITE CALIBRATION ***")
