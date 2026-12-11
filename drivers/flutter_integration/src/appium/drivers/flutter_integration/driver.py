#!/usr/bin/env python

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from typing import TypeVar, cast

from selenium.common.exceptions import WebDriverException

from appium.webdriver.appium_connection import AppiumConnection
from appium.webdriver.webdriver import WebDriver

__all__ = ['FlutterIntegrationDriver']

_D = TypeVar('_D', bound=WebDriver)


class FlutterIntegrationDriver(WebDriver):
    """WebDriver client for the Appium Flutter Integration driver.

    One class for all Flutter platforms (Android and iOS). Requires Appium 3.
    See https://github.com/AppiumTestDistribution/appium-flutter-integration-driver
    """

    def unwrap(self, driver_class: type[_D]) -> _D:
        """Create a driver of the platform that talks to the same session.

        Use it for the commands of UiAutomator2, XCUITest or Mac2 that this driver
        does not have. The server forwards them to the embedded driver::

            android = driver.unwrap(UiAutomator2Driver)
            android.install_app('/path/to/app.apk')

        The platform driver module has to be installed. The returned driver shares the
        command executor of this one, so it uses the same HTTP client and configuration.
        It does not own the session: its `quit()` raises, quit this driver instead.
        A new instance is created on every call.

        Args:
            driver_class: The class of the platform driver.

        Returns:
            The platform driver bound to the session of this driver.

        Raises:
            TypeError: `driver_class` is not a subclass of `WebDriver`.
            WebDriverException: The session has been quit.
        """
        if not (isinstance(driver_class, type) and issubclass(driver_class, WebDriver)):
            raise TypeError(f'{driver_class!r} is not an Appium driver class')
        if not self.session_id:
            raise WebDriverException('There is no active session to unwrap')
        # no capabilities here: the direct connect endpoint is already applied to the shared executor
        platform = driver_class.attach_to(self.session_id, cast(AppiumConnection, self.command_executor))
        platform.caps = self.caps

        def quit_not_allowed() -> None:
            raise WebDriverException('An unwrapped driver does not own the session, quit the Flutter driver instead')

        platform.quit = quit_not_allowed  # type: ignore[method-assign]
        return platform
