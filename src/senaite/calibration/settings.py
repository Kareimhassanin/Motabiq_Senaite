# -*- coding: utf-8 -*-
#
# Registry-backed settings schema for senaite.calibration
#
# Settings are stored in Plone's registry (portal_registry) and exposed
# via a control panel form at /calibration-settings.
#
from plone.app.registry.browser.controlpanel import ControlPanelFormWrapper
from plone.app.registry.browser.controlpanel import RegistryEditForm
from plone.autoform import directives
from plone.supermodel import model
from senaite.calibration import senaiteMessageFactory as _
from zope import schema
from zope.interface import Interface


class ICalibrationSettings(Interface):
    """Schema for senaite.calibration registry settings."""

    # ── Lab Mode ─────────────────────────────────────────────────────────────
    lab_mode = schema.Choice(
        title=_(u"Laboratory Mode"),
        description=_(
            u"Select how this installation operates:\n"
            u"  Testing Lab – shows only analysis/testing workflows.\n"
            u"  Calibration Lab – shows only calibration workflows.\n"
            u"  Both – all features visible (default)."
        ),
        values=[u"testing", u"calibration", u"both"],
        default=u"both",
        required=True,
    )

    # ── Organisation / Branding ───────────────────────────────────────────────
    lab_name = schema.TextLine(
        title=_(u"Laboratory Name"),
        description=_(u"Displayed on certificates and the portal title bar."),
        default=u"Motabiq 360 Senaite",
        required=False,
    )

    lab_accreditation_body = schema.TextLine(
        title=_(u"Accreditation Body"),
        description=_(u"e.g. UKAS, EGAC, SASO …"),
        required=False,
    )

    lab_accreditation_number = schema.TextLine(
        title=_(u"Accreditation Number"),
        required=False,
    )

    lab_address = schema.Text(
        title=_(u"Laboratory Address"),
        description=_(u"Printed on calibration certificates."),
        required=False,
    )

    # ── Email Notifications ───────────────────────────────────────────────────
    notify_client_on_certificate_issue = schema.Bool(
        title=_(u"Notify Client on Certificate Issue"),
        description=_(
            u"Send an email to the client when a calibration certificate is issued."
        ),
        default=True,
        required=False,
    )

    notify_lab_manager_on_due_standards = schema.Bool(
        title=_(u"Notify Lab Manager on Overdue Reference Standards"),
        description=_(
            u"Send a daily digest to Lab Managers when reference standards "
            u"exceed their calibration due date."
        ),
        default=True,
        required=False,
    )

    certificate_email_from = schema.TextLine(
        title=_(u"Notification From Address"),
        description=_(u"The From: address used in certificate notification emails."),
        default=u"noreply@motabiq360.com",
        required=False,
    )

    certificate_email_subject = schema.TextLine(
        title=_(u"Certificate Email Subject"),
        default=u"Your Calibration Certificate is Ready – {cert_number}",
        required=False,
    )

    # ── Certificate Defaults ──────────────────────────────────────────────────
    default_coverage_factor_k = schema.Float(
        title=_(u"Default Coverage Factor (k)"),
        description=_(
            u"Applied to all new CalibrationResult rows. "
            u"k=2 → ~95.45% confidence (normal distribution)."
        ),
        default=2.0,
        required=False,
    )

    default_conformance_statement = schema.Text(
        title=_(u"Default Conformance Statement"),
        description=_(u"Pre-filled on every new CalibrationCertificate."),
        default=(
            u"The results reported in this certificate relate only to the item(s) tested. "
            u"Conformance has been determined using the Simple Acceptance decision rule "
            u"(ILAC-G8:09/2019) where the expanded uncertainty of measurement is "
            u"taken into account."
        ),
        required=False,
    )


class CalibrationSettingsControlPanel(RegistryEditForm):
    """Control panel form for senaite.calibration settings."""

    schema = ICalibrationSettings
    schema_prefix = "senaite.calibration"
    label = _(u"Motabiq 360 Senaite – Calibration Settings")
    description = _(
        u"Configure the laboratory mode, branding, email notifications, "
        u"and certificate defaults."
    )


class CalibrationSettingsView(ControlPanelFormWrapper):
    """View wrapper for the calibration settings control panel."""

    form = CalibrationSettingsControlPanel


def get_setting(name, default=None):
    """
    Helper to retrieve a senaite.calibration setting from the registry.

    Usage:
        from senaite.calibration.settings import get_setting
        mode = get_setting('lab_mode', 'both')
    """
    try:
        from plone.registry.interfaces import IRegistry
        from zope.component import getUtility
        registry = getUtility(IRegistry)
        proxy = registry.forInterface(ICalibrationSettings, prefix="senaite.calibration")
        return getattr(proxy, name, default)
    except Exception:
        return default


def get_lab_mode():
    """Return the current lab_mode: 'testing', 'calibration', or 'both'."""
    return get_setting("lab_mode", "both")


def is_testing_lab():
    """True if the system is configured to show testing/analysis workflows."""
    mode = get_lab_mode()
    return mode in ("testing", "both")


def is_calibration_lab():
    """True if the system is configured to show calibration workflows."""
    mode = get_lab_mode()
    return mode in ("calibration", "both")
