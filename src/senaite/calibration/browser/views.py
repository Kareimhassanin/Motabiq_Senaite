# -*- coding: utf-8 -*-
#
# Browser views for senaite.calibration
#
from datetime import date

from Products.Five.browser import BrowserView
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile


class CalibrationWorkspaceView(BrowserView):
    """
    Calibration workspace / dashboard view.

    Shows:
    - Open calibration orders (draft + in_progress)
    - Instruments with calibration due within the next 30 days
    - Reference standards due for calibration
    - Recently issued certificates
    """

    template = ViewPageTemplateFile("templates/calibration_workspace.pt")

    def __call__(self):
        return self.template()

    def get_open_orders(self):
        """Return calibration orders in draft or in_progress state."""
        catalog = self.context.portal_catalog
        results = catalog(
            portal_type="CalibrationOrder",
            review_state=["draft", "in_progress"],
            sort_on="created",
            sort_order="descending",
        )
        return results

    def get_instruments_due_soon(self, days=30):
        """Return client instruments whose calibration is due within `days` days."""
        catalog = self.context.portal_catalog
        today = date.today()
        from DateTime import DateTime
        end = DateTime(today.year, today.month, today.day) + days
        results = catalog(
            portal_type="ClientInstrument",
            getNextCalibrationDue={
                "query": [DateTime(), end],
                "range": "minmax",
            },
            sort_on="getNextCalibrationDue",
        )
        return results

    def get_standards_due(self):
        """Return reference standards whose calibration due date has passed."""
        catalog = self.context.portal_catalog
        results = catalog(
            portal_type="MeasurementStandard",
            getCalibrationDueDate={
                "query": DateTime(),
                "range": "max",
            },
            sort_on="getCalibrationDueDate",
        )
        return results

    def get_recent_certificates(self, limit=10):
        """Return the `limit` most recently issued calibration certificates."""
        catalog = self.context.portal_catalog
        results = catalog(
            portal_type="CalibrationCertificate",
            sort_on="created",
            sort_order="descending",
        )
        return results[:limit]


class CalibrationCertificateView(BrowserView):
    """
    Print-ready calibration certificate view.
    Presents all certificate fields formatted for printing / PDF generation.
    Linked from the 'Print Certificate' action.
    """

    template = ViewPageTemplateFile("templates/calibration_certificate.pt")

    def __call__(self):
        return self.template()

    def get_result_rows(self):
        """
        Return CalibrationResult items from the parent CalibrationOrder
        that this certificate was generated from.
        """
        order_id = getattr(self.context, "calibration_order_id", None)
        if not order_id:
            return []
        catalog = self.context.portal_catalog
        brains = catalog(
            portal_type="CalibrationResult",
            path={"query": "/".join(self.context.getPhysicalPath()[:-1])},
        )
        return [b.getObject() for b in brains]

    def format_date(self, d):
        """Format a date or datetime object for display."""
        if d is None:
            return u""
        if hasattr(d, "strftime"):
            return d.strftime("%Y-%m-%d")
        return str(d)

    def overall_result_css_class(self):
        """Return a CSS class name based on overall result for colouring."""
        result = getattr(self.context, "overall_result", u"")
        mapping = {
            "PASS": "calib-pass",
            "FAIL": "calib-fail",
            "PASS with Exceptions": "calib-conditional",
        }
        return mapping.get(result, "calib-info")
