# -*- coding: utf-8 -*-
#
# CSV Batch Import view for CalibrationResults
#
# Accepts a CSV file with columns mapping to CalibrationResult fields.
# Validates, previews, and then bulk-creates CalibrationResult objects
# inside the selected CalibrationOrder.
#
# Expected CSV columns (header row required):
#   nominal_value, unit, reference_reading, uut_reading,
#   repeated_readings (comma-separated within quotes), max_permissible_error,
#   u_reference, coverage_factor_reference, coverage_factor_k, remarks
#
# Only the first 4 columns are mandatory; all others optional.
#
import csv
import io
import logging

from Products.Five.browser import BrowserView
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from plone.protect import CheckAuthenticator

from senaite.calibration import senaiteMessageFactory as _
from senaite.calibration.calculations import compute_uncertainty_budget

logger = logging.getLogger("senaite.calibration")

REQUIRED_COLUMNS = ["nominal_value", "unit", "reference_reading", "uut_reading"]
OPTIONAL_FLOAT_COLUMNS = [
    "max_permissible_error",
    "u_reference",
    "coverage_factor_reference",
    "coverage_factor_k",
]


class ImportCalibrationResultsView(BrowserView):
    """
    CSV batch import for CalibrationResult rows.

    GET  → show the upload form
    POST → parse the CSV, compute uncertainty, preview rows, then on confirm create objects
    """

    template = ViewPageTemplateFile("templates/import_calibration_results.pt")

    def __init__(self, context, request):
        super(ImportCalibrationResultsView, self).__init__(context, request)
        self.errors = []
        self.preview_rows = []
        self.imported_count = 0

    def __call__(self):
        request = self.request

        if request.method == "POST":
            # CSRF check
            try:
                CheckAuthenticator(request)
            except Exception:
                self.errors.append(u"CSRF token mismatch – please refresh and try again.")
                return self.template()

            action = request.form.get("action", "")

            if action == "preview":
                self._parse_csv()
            elif action == "import" and not self.errors:
                self._parse_csv()
                if not self.errors:
                    self._create_objects()

        return self.template()

    # ── CSV Parsing ───────────────────────────────────────────────────────────

    def _parse_csv(self):
        """Parse the uploaded CSV and populate self.preview_rows."""
        upload = self.request.form.get("csv_file", None)
        if not upload or not hasattr(upload, "read"):
            self.errors.append(u"Please select a CSV file to upload.")
            return

        content = upload.read()
        if not content:
            self.errors.append(u"Uploaded file is empty.")
            return

        # Handle BOM and decode
        if isinstance(content, bytes):
            content = content.decode("utf-8-sig", errors="replace")

        reader = csv.DictReader(io.StringIO(content))

        # Validate headers
        if reader.fieldnames is None:
            self.errors.append(u"Could not read CSV headers.")
            return

        headers = [h.strip().lower() for h in reader.fieldnames]
        missing = [c for c in REQUIRED_COLUMNS if c not in headers]
        if missing:
            self.errors.append(
                u"Missing required columns: %s" % u", ".join(missing)
            )
            return

        rows = []
        for lineno, row in enumerate(reader, start=2):
            parsed, row_errors = self._parse_row(row, lineno)
            if row_errors:
                self.errors.extend(row_errors)
            else:
                rows.append(parsed)

        self.preview_rows = rows

    def _parse_row(self, row, lineno):
        """Parse and validate a single CSV row. Returns (dict, errors)."""
        errors = []
        parsed = {}

        # Clean keys
        row = {k.strip().lower(): v.strip() for k, v in row.items() if k}

        # Required float fields
        for col in ["nominal_value", "reference_reading", "uut_reading"]:
            try:
                parsed[col] = float(row[col])
            except (KeyError, ValueError):
                errors.append(u"Row %d: invalid or missing '%s'" % (lineno, col))

        # Unit (required string)
        parsed["unit"] = row.get("unit", u"").strip()
        if not parsed["unit"]:
            errors.append(u"Row %d: 'unit' is required." % lineno)

        if errors:
            return parsed, errors

        # Optional float fields
        for col in OPTIONAL_FLOAT_COLUMNS:
            val = row.get(col, "").strip()
            parsed[col] = float(val) if val else None

        # Repeated readings (comma-separated string within the CSV cell)
        rr_raw = row.get("repeated_readings", "").strip()
        repeated = []
        if rr_raw:
            for token in rr_raw.split(";"):
                token = token.strip()
                if token:
                    try:
                        repeated.append(float(token))
                    except ValueError:
                        pass
        parsed["repeated_readings"] = repeated

        parsed["remarks"] = row.get("remarks", u"")

        # Auto-compute uncertainty budget
        resolution = parsed.get("resolution")
        budget = compute_uncertainty_budget(
            uut_reading=parsed["uut_reading"],
            reference_reading=parsed["reference_reading"],
            resolution=resolution,
            repeated_readings=repeated or None,
            u_reference_expanded=parsed.get("u_reference"),
            k_reference=parsed.get("coverage_factor_reference") or 2.0,
            max_permissible_error=parsed.get("max_permissible_error"),
            coverage_factor_k=parsed.get("coverage_factor_k") or 2.0,
        )
        parsed.update(budget)

        return parsed, []

    # ── Object Creation ───────────────────────────────────────────────────────

    def _create_objects(self):
        """Create CalibrationResult items from self.preview_rows inside context."""
        from plone.api.content import create
        order = self.context  # Must be a CalibrationOrder

        count = 0
        for i, row in enumerate(self.preview_rows):
            try:
                title = u"Result %03d – %.4g %s" % (i + 1, row["nominal_value"], row["unit"])
                obj = create(
                    container=order,
                    type="CalibrationResult",
                    title=title,
                )
                # Set calculated fields
                for field in [
                    "nominal_value", "unit", "reference_reading", "uut_reading",
                    "error", "correction",
                    "u_type_a", "u_resolution", "u_reference", "u_combined",
                    "u_expanded", "coverage_factor_k",
                    "max_permissible_error", "within_mpe", "pass_fail", "en_number",
                    "remarks",
                ]:
                    if field in row and row[field] is not None:
                        setattr(obj, field, row[field])

                # Store raw repeated readings as CSV text
                if row.get("repeated_readings"):
                    obj.repeated_readings_csv = u"; ".join(
                        str(r) for r in row["repeated_readings"]
                    )

                obj.reindexObject()
                count += 1
            except Exception as exc:
                logger.error("Failed to create CalibrationResult row %d: %s" % (i, str(exc)))

        self.imported_count = count
        logger.info("Imported %d CalibrationResult rows into %s" % (count, order.getId()))

    # ── Template helpers ──────────────────────────────────────────────────────

    def has_errors(self):
        return bool(self.errors)

    def csv_template_url(self):
        """Return URL to download a blank CSV template."""
        return self.context.absolute_url() + "/calibration_csv_template"
