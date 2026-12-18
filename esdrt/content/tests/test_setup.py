"""Setup tests: moment.js bundle, plone.app.caching, disabled core pages."""

from esdrt.content.browser.attachmentdownload import Download
from esdrt.content.testing import ESDRT_CONTENT_FUNCTIONAL_TESTING
from esdrt.content.testing import ESDRT_CONTENT_INTEGRATION_TESTING
from esdrt.content.upgrades import evolve_2006
from plone import api
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD
from plone.base.interfaces.resources import IBundleRegistry
from plone.base.utils import get_installer
from plone.registry.interfaces import IRegistry
from plone.testing.zope import Browser
from z3c.caching.registry import lookup
from zope.component import getUtility

import unittest


class TestSetup(unittest.TestCase):

    layer = ESDRT_CONTENT_INTEGRATION_TESTING

    def test_installed(self):
        installer = get_installer(self.layer["portal"], self.layer["request"])
        self.assertTrue(installer.is_product_installed("esdrt.content"))
        self.assertTrue(installer.is_product_installed("plone.app.caching"))


class TestMomentBundle(unittest.TestCase):
    """The unused global moment.js bundle is removed."""

    layer = ESDRT_CONTENT_INTEGRATION_TESTING

    def setUp(self):
        self.portal = self.layer["portal"]
        self.registry = getUtility(IRegistry)

    def test_no_global_bundle(self):
        self.assertEqual(evolve_2006.moment_keys(self.registry), [])

    def test_upgrade_removes_bundle(self):
        self.registry.registerInterface(
            IBundleRegistry, prefix=evolve_2006.MOMENT_BUNDLE_PREFIX
        )
        self.assertTrue(evolve_2006.moment_keys(self.registry))
        evolve_2006.remove_moment_bundle(self.portal.portal_setup)
        self.assertEqual(evolve_2006.moment_keys(self.registry), [])


class TestCaching(unittest.TestCase):
    """plone.app.caching sends Cache-Control on content and resources."""

    layer = ESDRT_CONTENT_INTEGRATION_TESTING

    def assertCachingSettings(self):
        self.assertTrue(
            api.portal.get_registry_record(
                "plone.caching.interfaces.ICacheSettings.enabled"
            )
        )
        mapping = api.portal.get_registry_record(
            "plone.caching.interfaces.ICacheSettings.operationMapping"
        )
        content = {
            rule: op for rule, op in mapping.items() if rule.startswith("plone.content.")
        }
        self.assertTrue(content)
        self.assertEqual(set(content.values()), {"plone.app.caching.noCaching"})
        self.assertEqual(
            mapping["plone.stableResource"], "plone.app.caching.strongCaching"
        )

    def test_caching_settings(self):
        self.assertCachingSettings()

    def test_upgrade_enables_caching(self):
        api.portal.set_registry_record(
            "plone.caching.interfaces.ICacheSettings.enabled", False
        )
        api.portal.set_registry_record(
            "plone.caching.interfaces.ICacheSettings.operationMapping", {}
        )
        evolve_2006.apply_caching_settings(self.layer["portal"].portal_setup)
        self.assertCachingSettings()


def open_page(layer, path, auth=True):
    """Open a portal page in a test browser, as site owner by default."""
    browser = Browser(layer["app"])
    browser.raiseHttpErrors = False
    if auth:
        browser.addHeader(
            "Authorization", f"Basic {SITE_OWNER_NAME}:{SITE_OWNER_PASSWORD}"
        )
    browser.open(layer["portal"].absolute_url() + path)
    return browser


class TestCachingHeaders(unittest.TestCase):

    layer = ESDRT_CONTENT_FUNCTIONAL_TESTING

    NO_CACHE = "max-age=0, must-revalidate, private"

    def test_content_view_has_cache_control(self):
        browser = open_page(self.layer, "")
        self.assertEqual(browser.headers["Cache-Control"], self.NO_CACHE)

    def test_attachment_downloads_are_not_cached(self):
        view = Download(self.layer["portal"], self.layer["request"])
        self.assertEqual(lookup(view), "plone.content.file")


class TestDisabledViews(unittest.TestCase):
    """Site search and the contact form are not used: 404."""

    layer = ESDRT_CONTENT_FUNCTIONAL_TESTING

    def assertNotFound(self, path, auth=True):
        status = open_page(self.layer, path, auth).headers["status"]
        self.assertTrue(status.startswith("404"), path)

    def test_search_disabled(self):
        for path in (
            "/@@search",
            "/search?sort_on=a&sort_on=b",
            "/@@ajax-search?SearchableText=x",
            "/search_rss?sort_on=a&sort_on=b",
        ):
            self.assertNotFound(path)

    def test_contact_info_disabled(self):
        for path in ("/contact-info", "/contact-info-email"):
            self.assertNotFound(path, auth=False)

    def test_no_search_link(self):
        self.assertNotIn('rel="search"', open_page(self.layer, "").contents)
