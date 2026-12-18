import logging
import os

from plone.app.registry.exportimport.handler import RegistryImporter
from plone.registry.interfaces import IRegistry
from Products.GenericSetup.context import SetupEnviron
from zope.component import getUtility


logger = logging.getLogger(__name__)

MOMENT_BUNDLE_PREFIX = "plone.bundles/esdrt-content-moment"

CACHING_XML = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "profiles", "default", "registry", "caching.xml",
)


class _NoPurgeEnviron(SetupEnviron):
    def shouldPurge(self):
        return False


def moment_keys(registry):
    prefix = MOMENT_BUNDLE_PREFIX + "."
    return [k for k in registry.records.keys() if k.startswith(prefix)]


def remove_moment_bundle(_):
    """Remove the global moment.js bundle.

    No page uses it: the theme bundles its own moment.js.
    """
    registry = getUtility(IRegistry)
    keys = moment_keys(registry)
    for key in keys:
        del registry.records[key]
    logger.info("Removed %s moment bundle registry records.", len(keys))


def apply_caching_settings(_):
    """Apply only our caching settings.

    plone.app.caching itself is installed by the upgradeDepends in
    configure.zcml. The rest of our registry is not re-imported, so
    settings changed through the web are kept.
    """
    with open(CACHING_XML, "rb") as f:
        RegistryImporter(getUtility(IRegistry), _NoPurgeEnviron()).importDocument(
            f.read()
        )
    logger.info("Applied caching settings.")
