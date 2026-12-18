from plone.app.testing import FunctionalTesting
from plone.app.testing import IntegrationTesting
from plone.app.testing import PLONE_FIXTURE
from plone.app.testing import PloneSandboxLayer
from plone.app.testing import applyProfile

import esdrt.content
from esdrt.content.setuphandlers import LDAP_PLUGIN_ID


class EsdrtContentLayer(PloneSandboxLayer):
    defaultBases = (PLONE_FIXTURE,)

    def setUpZope(self, app, configurationContext):
        # z3c.autoinclude / plone.autoinclude is disabled in the Plone
        # fixture: load the dependencies explicitly.
        import collective.deletepermission
        import collective.z3cform.datagridfield
        import pas.plugins.ldap
        import pas.plugins.ldap.plonecontrolpanel
        import plone.app.caching
        import plone.app.dexterity
        import yafowil.plone

        for package in (
            plone.app.dexterity,
            plone.app.caching,
            pas.plugins.ldap,
            pas.plugins.ldap.plonecontrolpanel,
            collective.z3cform.datagridfield,
            collective.deletepermission,
            yafowil.plone,
            esdrt.content,
        ):
            self.loadZCML(package=package)

    def setUpPloneSite(self, portal):
        applyProfile(portal, "esdrt.content:default")
        # No LDAP server in tests.
        del portal["acl_users"][LDAP_PLUGIN_ID]


ESDRT_CONTENT_FIXTURE = EsdrtContentLayer()

ESDRT_CONTENT_INTEGRATION_TESTING = IntegrationTesting(
    bases=(ESDRT_CONTENT_FIXTURE,),
    name="EsdrtContentLayer:IntegrationTesting",
)

ESDRT_CONTENT_FUNCTIONAL_TESTING = FunctionalTesting(
    bases=(ESDRT_CONTENT_FIXTURE,),
    name="EsdrtContentLayer:FunctionalTesting",
)
