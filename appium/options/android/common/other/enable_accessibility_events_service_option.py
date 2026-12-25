# Licensed to the Software Freedom Conservancy (SFC) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The SFC licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.


from appium.options.common.supports_capabilities import SupportsCapabilities

ENABLE_ACCESSIBILITY_EVENTS_SERVICE = 'enableAccessibilityEventsService'


class EnableAccessibilityEventsServiceOption(SupportsCapabilities):
    @property
    def enable_accessibility_events_service(self) -> bool | None:
        """
        Whether the no-op accessibility service of Appium Settings is enabled.
        """
        return self.get_capability(ENABLE_ACCESSIBILITY_EVENTS_SERVICE)

    @enable_accessibility_events_service.setter
    def enable_accessibility_events_service(self, value: bool) -> None:
        """
        Whether to enable the no-op accessibility service of Appium Settings for the duration
        of the session. Chrome does not emit accessibility events for web content if
        UiAutomation is the only accessibility client, so accessibility caches may return
        stale web content without it. Not enabled by default.
        Enabling it also stops the driver from suppressing accessibility services, unless
        disable_suppress_accessibility_service is explicitly set to False.
        """
        self.set_capability(ENABLE_ACCESSIBILITY_EVENTS_SERVICE, value)
