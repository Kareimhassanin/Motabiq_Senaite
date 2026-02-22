# -*- coding: utf-8 -*-
"""
senaite.impress integration for CalibrationCertificate.

Registers a custom report model that senaite.impress can use to generate
a print-quality PDF from a CalibrationCertificate.

Requirements:
    senaite.impress must be installed alongside senaite.calibration.
    If not installed, the class is still harmlessly importable.
"""
import logging

logger = logging.getLogger("senaite.calibration")

try:
    from senaite.impress.reportmodel import ReportModel as BaseReportModel
    IMPRESS_AVAILABLE = True
except ImportError:
    IMPRESS_AVAILABLE = False
    # Fallback base class so the module can always be imported
    class BaseReportModel(object):
        def __init__(self, uid, *args, **kwargs):
            pass


class CalibrationCertificateReport(BaseReportModel):
    """
    senaite.impress report model for CalibrationCertificate.

    Exposes helpers that the impress template can call:
        report.get_result_rows()    → list of CalibrationResult objs
        report.overall_result       → 'PASS' / 'FAIL' / 'INFORMATION ONLY'
        report.format_date(d)       → formatted date string
        report.lab_name             → from registry settings
    """

    # Template file (relative to this package's browser/templates/)
    template = "calibration_certificate_impress"

    def __init__(self, uid, *args, **kwargs):
        super(CalibrationCertificateReport, self).__init__(uid, *args, **kwargs)
        self._cert = self._resolve(uid)

    def _resolve(self, uid):
        try:
            from plone.api.content import get as get_content
            return get_content(UID=uid)
        except Exception:
            return None

    @property
    def title(self):
        return getattr(self._cert, "title", u"Calibration Certificate")

    @property
    def certificate_number(self):
        return getattr(self._cert, "certificate_number", u"")

    @property
    def overall_result(self):
        return getattr(self._cert, "overall_result", u"INFORMATION ONLY")

    @property
    def lab_name(self):
        from senaite.calibration.settings import get_setting
        return get_setting("lab_name", u"Motabiq 360 Senaite")

    def get_result_rows(self):
        """Return CalibrationResult child objects from the linked order."""
        if self._cert is None:
            return []
        catalog = self._cert.portal_catalog
        order_id = getattr(self._cert, "calibration_order_id", None)
        if not order_id:
            return []
        brains = catalog(
            portal_type="CalibrationResult",
            path={"query": "/".join(self._cert.getPhysicalPath()[:-1])},
        )
        return [b.getObject() for b in brains]

    def format_date(self, d):
        if d is None:
            return u""
        if hasattr(d, "strftime"):
            return d.strftime("%Y-%m-%d")
        return str(d)

    @property
    def is_accredited(self):
        from senaite.calibration.settings import get_setting
        return bool(get_setting("lab_accreditation_number", None))
