# -*- coding: utf-8 -*-
"""
Motabiq 360 Senaite – Branding override view.

Injects the custom site title and logo into existing Senaite page templates
using z3c.jbot template overrides and a custom viewlet.
"""
from Products.Five.browser import BrowserView
from Products.Five.browser.pagetemplatefile import ViewPageTemplateFile

from senaite.calibration.settings import get_setting


class LogoViewlet(BrowserView):
    """Replaces the default Plone/Senaite logo with the Motabiq 360 logo."""

    template = ViewPageTemplateFile("templates/logo_viewlet.pt")

    def __call__(self):
        return self.template()

    def logo_url(self):
        return "%s/++resource++senaite.calibration.static/motabiq360_logo.png" % (
            self.context.portal_url()
        )

    def portal_title(self):
        return get_setting("lab_name", u"Motabiq 360 Senaite")
