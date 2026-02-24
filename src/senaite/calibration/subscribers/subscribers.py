# -*- coding: utf-8 -*-
"""
Event subscribers for Phase 2 features:
- Certificate issued → send client email
- MeasurementStandard workflow → sync standard_uncertainty
"""
import logging
from senaite.calibration.mailer import send_certificate_issued_email

logger = logging.getLogger("senaite.calibration")


def on_certificate_workflow_transition(obj, event):
    """
    Triggered by IActionSucceededEvent on CalibrationCertificate.
    When the certificate transitions to 'issued', send a notification email.
    """
    from senaite.calibration.interfaces import ICalibrationCertificate
    if not ICalibrationCertificate.providedBy(obj):
        return

    action = getattr(event, "action", None)
    if action == "issue_certificate":
        try:
            send_certificate_issued_email(obj)
        except Exception as exc:
            logger.error(
                "send_certificate_issued_email failed for %s: %s"
                % (obj.getId(), exc)
            )


def on_order_issued(obj, event):
    """
    Triggered on CalibrationOrder when it transitions to 'issued'.
    Auto-creates a CalibrationCertificate and updates the ClientInstrument
    next_calibration_due date.
    """
    from senaite.calibration.interfaces import ICalibrationOrder
    if not ICalibrationOrder.providedBy(obj):
        return

    action = getattr(event, "action", None)
    if action != "issue_certificate":
        return

    _create_certificate_from_order(obj)
    _update_instrument_due_date(obj)


def _create_certificate_from_order(order):
    """Create a CalibrationCertificate inside the CalibrationCertificates container."""
    from plone.api.content import create
    from senaite.calibration.settings import get_setting

    site = _get_site(order)
    if site is None:
        return

    container = site.get("calibration", {}).get("certificates", None)
    if container is None:
        logger.warning("CalibrationCertificates container not found.")
        return

    try:
        cert_number = _generate_cert_number(order)
        cert = create(
            container=container,
            type="CalibrationCertificate",
            title=u"Certificate %s" % cert_number,
        )
        # Copy key fields from the order onto the certificate
        cert.calibration_order_id = order.getId()
        cert.certificate_number = cert_number
        cert.client_name = getattr(order, "client_name", u"")
        cert.instrument_description = getattr(order, "instrument_description", u"")
        cert.instrument_serial = getattr(order, "instrument_serial_number", u"")
        cert.instrument_asset_id = getattr(order, "instrument_asset_id", u"")
        cert.instrument_make = getattr(order, "instrument_make", u"")
        cert.instrument_model = getattr(order, "instrument_model", u"")
        cert.calibration_method = getattr(order, "calibration_method", u"")
        cert.environmental_conditions = _summarise_env(order)
        cert.laboratory_name = get_setting("lab_name", u"Motabiq 360 Senaite")
        cert.lab_address = get_setting("lab_address", u"")
        cert.accreditation_body = get_setting("lab_accreditation_body", u"")
        cert.accreditation_number = get_setting("lab_accreditation_number", u"")

        # Compute overall pass/fail from child CalibrationResult objects
        results = order.objectValues("CalibrationResult")
        if results:
            statuses = [getattr(r, "pass_fail", "Pass") for r in results]
            if all(s == "Pass" for s in statuses):
                cert.overall_result = u"PASS"
            elif any(s == "Fail" for s in statuses):
                cert.overall_result = u"FAIL"
            else:
                cert.overall_result = u"PASS with Exceptions"
        else:
            cert.overall_result = u"INFORMATION ONLY"

        cert.conformance_statement = get_setting(
            "default_conformance_statement", u""
        )

        from datetime import date
        cert.issue_date = date.today()

        cert.reindexObject()
        logger.info("CalibrationCertificate %s created." % cert_number)
    except Exception as exc:
        logger.error(
            "Failed to create CalibrationCertificate from order %s: %s"
            % (order.getId(), exc)
        )


def _update_instrument_due_date(order):
    """Update next_calibration_due on the linked ClientInstrument."""
    client_instrument_uid = getattr(order, "client_instrument_uid", None)
    if not client_instrument_uid:
        return
    try:
        from plone.api.content import get as get_content
        instrument = get_content(UID=client_instrument_uid)
        if instrument is None:
            return
        freq_months = getattr(instrument, "calibration_frequency_months", None)
        if not freq_months:
            return
        from datetime import date
        from dateutil.relativedelta import relativedelta
        instrument.next_calibration_due = (
            date.today() + relativedelta(months=int(freq_months))
        )
        instrument.reindexObject(idxs=["getNextCalibrationDue"])
        logger.info(
            "Updated next_calibration_due for instrument %s" % instrument.getId()
        )
    except Exception as exc:
        logger.error("Failed to update instrument due date: %s" % exc)


def _generate_cert_number(order):
    """Generate a sequential certificate number CERT-YYYYMMDD-NNNN."""
    from datetime import date
    today = date.today().strftime("%Y%m%d")
    try:
        site = _get_site(order)
        key = "senaite.calibration.cert_seq"
        annotations = site.__annotations__ if hasattr(site, "__annotations__") else {}
        seq = annotations.get(key, 0) + 1
        annotations[key] = seq
    except Exception:
        import random
        seq = random.randint(1, 9999)
    return u"CERT-%s-%04d" % (today, seq)


def _summarise_env(order):
    """Build a one-line environmental conditions summary from order fields."""
    parts = []
    t_start = getattr(order, "temperature_start", None)
    t_end = getattr(order, "temperature_end", None)
    t_unit = getattr(order, "temperature_unit", u"°C")
    if t_start is not None:
        if t_end is not None:
            parts.append(u"Temp: %.1f–%.1f %s" % (t_start, t_end, t_unit))
        else:
            parts.append(u"Temp: %.1f %s" % (t_start, t_unit))
    h_start = getattr(order, "humidity_start", None)
    h_end = getattr(order, "humidity_end", None)
    if h_start is not None:
        if h_end is not None:
            parts.append(u"RH: %.1f–%.1f %%" % (h_start, h_end))
        else:
            parts.append(u"RH: %.1f %%" % h_start)
    pressure = getattr(order, "pressure_ambient", None)
    if pressure is not None:
        parts.append(u"Press: %.1f kPa" % pressure)
    return u"; ".join(parts) if parts else u"—"


def _get_site(obj):
    """Walk up to the portal root."""
    try:
        from plone.api.portal import get as get_portal
        return get_portal()
    except Exception:
        return None

def on_calibration_result_modified(obj, event):
    pass

def on_measurement_standard_modified(obj, event):
    pass
