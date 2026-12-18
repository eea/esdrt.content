"""Plone core pages this portal does not use.

The site-wide search (@@search, @@ajax-search, search_rss) and the contact
form (contact-info, contact-info-email) are not needed and were flagged by
the security scan (HTTP parameter pollution on @@search, user enumeration
on contact-info), so they return 404 for our browser layer.
"""

from plone.app.layout.viewlets.common import ViewletBase
from Products.Five.browser import BrowserView
from zExceptions import NotFound


class DisabledView(BrowserView):
    def __call__(self, *args, **kwargs):
        raise NotFound(self.__name__)


class EmptyViewlet(ViewletBase):
    def render(self):
        return ""
