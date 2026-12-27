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

__all__ = ['SkipTriggerInputEventAfterSendkeysOption']

SKIP_TRIGGER_INPUT_EVENT_AFTER_SENDKEYS = 'skipTriggerInputEventAfterSendkeys'


class SkipTriggerInputEventAfterSendkeysOption(SupportsCapabilities):
    @property
    def skip_trigger_input_event_after_sendkeys(self) -> bool | None:
        """
        Whether to skip the additional input event after sending keys in a web
        context.
        """
        return self.get_capability(SKIP_TRIGGER_INPUT_EVENT_AFTER_SENDKEYS)

    @skip_trigger_input_event_after_sendkeys.setter
    def skip_trigger_input_event_after_sendkeys(self, value: bool) -> None:
        """
        Set it to true in order to not fire an additional input event on the
        input field after sending keys in a web context. The event helps if a JS
        framework (like React) does not respond to the input events that occur
        by default. It has no effect once a mobile: startAutomationSession is
        active, because the additional event is never fired then. Defaults to
        false.
        """
        self.set_capability(SKIP_TRIGGER_INPUT_EVENT_AFTER_SENDKEYS, value)
