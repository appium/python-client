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


from typing import Any

from selenium.common.exceptions import UnknownMethodException
from typing_extensions import Self

from appium.protocols.webdriver.can_execute_commands import CanExecuteCommands
from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts

from ..mobilecommand import MobileCommand as Command


class Location(CanExecuteCommands, CanExecuteScripts):
    caps: dict[str, Any]

    def toggle_location_services(self) -> Self:
        """Toggle the location services on the device.
        This API only reliably since Android 12 (API level 31)

        Android only.

        Returns:
            Union['WebDriver', 'Location']: Self instance
        """
        self.execute_script('mobile: toggleGps')
        return self

    def set_location(
        self,
        latitude: float | str,
        longitude: float | str,
        altitude: float | str | None = None,
        speed: float | str | None = None,
        satellites: float | str | None = None,
    ) -> Self:
        """Set the location of the device.

        On Appium 4, UiAutomator2, Espresso and XCUITest still implement the
        POST location endpoint. The Android execute-method fallback is only
        needed for reading the location.

        Args:
            latitude: String or numeric value between -90.0 and 90.00
            longitude: String or numeric value between -180.0 and 180.0
            altitude: String or numeric value (Android real device only)
            speed: String or numeric value larger than 0.0 (Android real devices only)
            satellites: String or numeric value of active GPS satellites in range 1..12. (Android emulators only)

        Returns:
            Union['WebDriver', 'Location']: Self instance
        """
        data = {
            'location': {
                'latitude': latitude,
                'longitude': longitude,
            }
        }
        if altitude is not None:
            data['location']['altitude'] = altitude
        if speed is not None:
            data['location']['speed'] = speed
        if satellites is not None:
            data['location']['satellites'] = satellites
        self.execute(Command.SET_LOCATION, data)
        return self

    @property
    def location(self) -> dict[str, float]:
        """Retrieves the current location

        Returns:
            A dictionary whose keys are
                - latitude (float)
                - longitude (float)
                - altitude (float)
        """
        try:
            return self.execute(Command.GET_LOCATION)['value']
        except UnknownMethodException as endpoint_error:
            platform = self.caps.get('platformName')
            if platform and str(platform).lower() != 'android':
                raise
            # Appium 4 delegates the location endpoint to drivers. Android
            # drivers expose the getter through this execute method.
            try:
                return self.execute_script('mobile: getGeolocation')
            except UnknownMethodException:
                # Attached sessions can lack platform capabilities.
                raise endpoint_error from None

    def _add_commands(self) -> None:
        """Add location endpoints. They are not int w3c spec."""
        self.command_executor.add_command(Command.GET_LOCATION, 'GET', '/session/$sessionId/location')
        self.command_executor.add_command(Command.SET_LOCATION, 'POST', '/session/$sessionId/location')
