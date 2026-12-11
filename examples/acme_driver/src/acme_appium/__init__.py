"""A sample client of the made-up "Acme" Appium driver, written the way a third party would write one.

It lives in its own top-level package: `appium.drivers.*` and `appium.plugins.*` are reserved for the modules of the
Appium Python client repository. It imports only the public modules listed in docs/extending/public-modules.md.
"""

from .by import AcmeBy
from .driver import AcmeDriver
from .logs_plugin import AcmeLogsMixin, AcmeLogsPlugin
from .options import AcmeOptions

__all__ = ['AcmeBy', 'AcmeDriver', 'AcmeLogsMixin', 'AcmeLogsPlugin', 'AcmeOptions']
