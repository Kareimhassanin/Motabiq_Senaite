# -*- coding: utf-8 -*-
"""CSV template download helper and other utility views."""
import csv
import io
from Products.Five.browser import BrowserView


class CSVTemplateDownloadView(BrowserView):
    """Serve a blank CSV template for CalibrationResult import."""

    HEADERS = [
        "nominal_value",
        "unit",
        "reference_reading",
        "uut_reading",
        "repeated_readings",
        "max_permissible_error",
        "u_reference",
        "coverage_factor_reference",
        "coverage_factor_k",
        "remarks",
    ]

    EXAMPLE_ROWS = [
        ["100", "°C", "100.08", "100.12", "100.11;100.12;100.13",
         "0.5", "0.05", "2", "2", "PT100 sensor"],
        ["200", "°C", "200.05", "200.10", "",
         "1.0", "0.08", "2", "2", ""],
        ["100", "kPa", "100.00", "100.18", "100.17;100.18;100.19",
         "1.5", "0.10", "2", "2", "Pressure gauge"],
    ]

    def __call__(self):
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(self.HEADERS)
        writer.writerows(self.EXAMPLE_ROWS)

        content = buf.getvalue()
        response = self.request.response
        response.setHeader("Content-Type", "text/csv; charset=utf-8")
        response.setHeader(
            "Content-Disposition",
            'attachment; filename="calibration_results_template.csv"'
        )
        return content.encode("utf-8")
