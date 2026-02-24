# -*- coding: utf-8 -*-
#
# Email notification utilities for senaite.calibration
#
# send_certificate_issued_email() – called by the workflow after_issue_certificate
# send_overdue_standards_digest()  – called by a daily cron/clock server trigger
#
import logging

from senaite.calibration import senaiteMessageFactory as _
from senaite.calibration.settings import get_setting

logger = logging.getLogger("senaite.calibration")

# ── Default email body templates ──────────────────────────────────────────────

CERTIFICATE_ISSUED_BODY = u"""\
Dear {client_name},

Please be informed that your Calibration Certificate has been issued.

  Certificate Number : {cert_number}
  Instrument         : {instrument_description}
  Serial Number      : {serial_number}
  Issue Date         : {issue_date}
  Valid Until        : {valid_until}
  Overall Result     : {overall_result}

You may download or print the certificate by following the link below:
  {cert_url}

If you have any questions, please contact us at {lab_name}.

Kind regards,
{lab_name}
{lab_address}
"""

OVERDUE_STANDARD_BODY = u"""\
Dear Lab Manager,

The following reference standards are overdue for calibration:

{standards_table}

Please arrange calibration to maintain measurement traceability.

-- senaite.calibration automated notification
"""


def _get_mail_host(portal):
    """Return the Plone MailHost utility."""
    from Products.CMFPlone.utils import safe_unicode
    try:
        return portal.MailHost
    except AttributeError:
        return None


def send_certificate_issued_email(certificate_obj):
    """
    Send a notification email to the client when a CalibrationCertificate
    changes to 'issued' state.

    Parameters
    ----------
    certificate_obj : CalibrationCertificate
        The newly issued certificate content object.
    """
    if not get_setting("notify_client_on_certificate_issue", True):
        return

    from plone.api.portal import get as get_portal
    portal = get_portal()
    mail_host = _get_mail_host(portal)
    if mail_host is None:
        logger.warning("No MailHost available – certificate email not sent.")
        return

    # Gather data from the certificate
    cert_number = getattr(certificate_obj, "certificate_number", u"—")
    client_name = getattr(certificate_obj, "client_name", u"Valued Client")
    instrument = getattr(certificate_obj, "instrument_description", u"")
    serial = getattr(certificate_obj, "instrument_serial", u"")
    issue_date = str(getattr(certificate_obj, "issue_date", u""))
    valid_until = str(getattr(certificate_obj, "valid_until", u""))
    overall = getattr(certificate_obj, "overall_result", u"")
    cert_url = certificate_obj.absolute_url()

    lab_name = get_setting("lab_name", u"Motabiq 360 Senaite")
    lab_address = get_setting("lab_address", u"")
    from_addr = get_setting("certificate_email_from", u"noreply@motabiq360.com")

    subject_tpl = get_setting(
        "certificate_email_subject",
        u"Your Calibration Certificate is Ready – {cert_number}"
    )
    subject = subject_tpl.format(cert_number=cert_number)

    body = CERTIFICATE_ISSUED_BODY.format(
        client_name=client_name,
        cert_number=cert_number,
        instrument_description=instrument,
        serial_number=serial,
        issue_date=issue_date,
        valid_until=valid_until,
        overall_result=overall,
        cert_url=cert_url,
        lab_name=lab_name,
        lab_address=lab_address,
    )

    # Try to find the client's email from the portal's contact/member information
    # In Senaite, clients have an email field on their Client content type.
    recipient_email = _resolve_client_email(certificate_obj)

    if not recipient_email:
        logger.warning(
            "No recipient email found for certificate %s – notification not sent."
            % cert_number
        )
        return

    try:
        mail_host.send(
            body.encode("utf-8"),
            mto=recipient_email,
            mfrom=from_addr,
            subject=subject,
            charset="utf-8",
        )
        logger.info("Certificate notification sent for %s to %s" % (cert_number, recipient_email))
    except Exception as exc:
        logger.error("Failed to send certificate email: %s" % str(exc))


def _resolve_client_email(certificate_obj):
    """
    Attempt to find the client email address.

    Checks (in order):
    1. The CalibrationOrder linked to the certificate
    2. The portal catalog for a Client object matching client_name
    """
    # Try via linked CalibrationOrder
    order_id = getattr(certificate_obj, "calibration_order_id", None)
    if order_id:
        catalog = certificate_obj.portal_catalog
        brains = catalog(portal_type="CalibrationOrder", id=order_id)
        if brains:
            order = brains[0].getObject()
            # Senaite 'Client' content type has an 'email' field
            client_name = getattr(order, "client_name", None)
            if client_name:
                client_brains = catalog(portal_type="Client", Title=client_name)
                if client_brains:
                    client_obj = client_brains[0].getObject()
                    return getattr(client_obj, "EmailAddress", None) or getattr(client_obj, "email", None)

    return None


def send_overdue_standards_digest(portal):
    """
    Send a digest email to all Lab Managers listing reference standards
    that are overdue for calibration.

    Intended to be called from a CronJob / ClockServer.
    """
    if not get_setting("notify_lab_manager_on_due_standards", True):
        return

    from DateTime import DateTime
    catalog = portal.portal_catalog
    overdue = catalog(
        portal_type="MeasurementStandard",
        getCalibrationDueDate={"query": DateTime(), "range": "max"},
    )

    if not overdue:
        return

    lines = [
        u"  {id:<20} {due}".format(
            id=b.getStandardId or b.getId,
            due=str(b.getCalibrationDueDate),
        )
        for b in overdue
    ]
    table = u"\n".join(lines)
    body = OVERDUE_STANDARD_BODY.format(standards_table=table)

    mail_host = _get_mail_host(portal)
    if mail_host is None:
        return

    from_addr = get_setting("certificate_email_from", "noreply@motabiq360.com")
    lab_name = get_setting("lab_name", "Motabiq 360 Senaite")

    # Collect Lab Manager emails from the acl_users
    try:
        from plone.api import user as plone_user
        managers = plone_user.get_users(roles=["LabManager"])
        recipients = [u.getProperty("email") for u in managers if u.getProperty("email")]
    except Exception:
        recipients = []

    for recipient in recipients:
        try:
            mail_host.send(
                body.encode("utf-8"),
                mto=recipient,
                mfrom=from_addr,
                subject=u"[%s] Overdue Reference Standards" % lab_name,
                charset="utf-8",
            )
        except Exception as exc:
            logger.error("Failed to send overdue digest to %s: %s" % (recipient, str(exc)))
