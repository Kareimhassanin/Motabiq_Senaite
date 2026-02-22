# -*- coding: utf-8 -*-
"""
Settings control panel view.
Handles GET (display) and POST (save) for calibration settings.
"""
import logging
from Products.Five.browser import BrowserView
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile
from plone.protect import CheckAuthenticator

logger = logging.getLogger("senaite.calibration")


class CalibrationSettingsView(BrowserView):
    """Simple settings admin view backed by plone.registry."""

    template = ViewPageTemplateFile("templates/calibration_settings.pt")

    REGISTRY_PREFIX = "senaite.calibration."

    FIELDS = {
        "lab_mode": str,
        "lab_name": str,
        "lab_accreditation_body": str,
        "lab_accreditation_number": str,
        "lab_address": str,
        "notify_client_on_certificate_issue": bool,
        "notify_lab_manager_on_due_standards": bool,
        "certificate_email_from": str,
        "certificate_email_subject": str,
        "default_coverage_factor_k": float,
        "default_conformance_statement": str,
    }

    def __call__(self):
        if self.request.method == "POST":
            try:
                CheckAuthenticator(self.request)
            except Exception:
                return self.template()
            action = self.request.form.get("action", "")
            if action == "save":
                self._save()
                self.request.response.redirect(
                    self.context.absolute_url()
                    + "/calibration-settings?saved=1"
                )
                return
        return self.template()

    def _get_registry(self):
        try:
            from plone.registry.interfaces import IRegistry
            from zope.component import getUtility
            return getUtility(IRegistry)
        except Exception:
            return None

    def current_setting(self, name):
        """Return the current registry value for a setting name."""
        registry = self._get_registry()
        if registry is None:
            return None
        try:
            return registry[self.REGISTRY_PREFIX + name]
        except (KeyError, Exception):
            return None

    def _save(self):
        """Write form values back to plone.registry."""
        registry = self._get_registry()
        if registry is None:
            return

        form = self.request.form

        for field, cast in self.FIELDS.items():
            raw = form.get(field, None)
            if cast == bool:
                # Checkbox – present means True, absent means False
                value = bool(raw)
            elif raw is not None:
                try:
                    value = cast(raw)
                except (ValueError, TypeError):
                    continue
            else:
                continue

            try:
                registry[self.REGISTRY_PREFIX + field] = value
            except Exception as exc:
                logger.warning("Could not save setting %s: %s" % (field, exc))
