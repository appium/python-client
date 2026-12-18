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

from typing import Any, Literal

from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts
from appium.webdriver.webelement import WebElement

__all__ = ['FlutterMixin']

# A finder id (see `FlutterFinder`) or a W3C element object
Finder = str | WebElement
WaitCondition = Literal['waitFor', 'waitForAbsent', 'waitForTappable']
OffsetType = Literal['bottomLeft', 'bottomRight', 'center', 'topLeft', 'topRight']


def _args(*args: Any) -> list[Any]:
    """The arguments without the unset (`None`) ones at the end."""
    values = list(args)
    while values and values[-1] is None:
        values.pop()
    return values


def _options(**options: Any) -> dict[str, Any]:
    return {k: v for k, v in options.items() if v is not None}


class FlutterMixin(CanExecuteScripts):
    """The `flutter:` scripts of the Flutter plugin, for a session that opted in with `appium:flutter`.

    They work in the `FLUTTER` context. Timeouts are in milliseconds. Methods that return the "reply" give the
    `{isError, response}` of the driver extension as it is, also when it reports a failure.
    """

    def execute_flutter(self, name: str, *args: Any) -> Any:
        """Runs `flutter:<name>` with the given arguments, for a script that has no method here."""
        return self.execute_script(f'flutter:{name}', *args)

    # waiting and assertions

    def wait_for(self, finder: Finder, timeout: int | None = None) -> Finder:
        """Waits until the finder is found; fails with a timeout error otherwise. Returns the finder."""
        self.execute_flutter('waitFor', *_args(finder, timeout))
        # not the reply: it would turn an element into a plain `WebElement`, which sends the raw id
        return finder

    def wait_for_absent(self, finder: Finder, timeout: int | None = None) -> Finder:
        """Waits until the finder is not found anymore."""
        self.execute_flutter('waitForAbsent', *_args(finder, timeout))
        return finder

    def wait_for_tappable(self, finder: Finder, timeout: int | None = None) -> Finder:
        """Waits until the finder is found and can be tapped."""
        self.execute_flutter('waitForTappable', *_args(finder, timeout))
        return finder

    def check_condition(self, condition: WaitCondition, finder: Finder, timeout: int | None = None) -> bool:
        """Whether a wait condition holds within the timeout (5000 ms by default), instead of failing."""
        return self.execute_flutter('checkCondition', *_args(condition, finder, timeout))

    def assert_visible(self, finder: Finder, timeout: int | None = None) -> None:
        """Fails unless the finder is found within the timeout (5000 ms by default)."""
        self.execute_flutter('assertVisible', *_args(finder, timeout))

    def assert_not_visible(self, finder: Finder, timeout: int | None = None) -> None:
        """Fails unless the finder is gone within the timeout (5000 ms by default)."""
        self.execute_flutter('assertNotVisible', *_args(finder, timeout))

    def assert_tappable(self, finder: Finder, timeout: int | None = None) -> None:
        """Fails unless the finder can be tapped within the timeout (5000 ms by default)."""
        self.execute_flutter('assertTappable', *_args(finder, timeout))

    def wait_for_condition(self, condition_name: str) -> Any:
        """Waits for a condition of the Flutter driver, by its name (for example `NoPendingFrameCondition`)."""
        return self.execute_flutter('waitForCondition', condition_name)

    def wait_until_no_transient_callbacks(self, timeout: int | None = None) -> Any:
        return self.execute_flutter('waitUntilNoTransientCallbacks', *_args(timeout))

    def wait_for_first_frame(self) -> Any:
        return self.execute_flutter('waitForFirstFrame')

    def set_frame_sync(self, enabled: bool, timeout: int | None = None) -> dict[str, Any]:
        """Turns the synchronization with the frames on or off. Returns the reply."""
        return self.execute_flutter('setFrameSync', *_args(enabled, timeout))

    # gestures and text

    def click_element(self, finder: Finder, timeout: int | None = None) -> Any:
        """Taps the element; `timeout` is 1000 ms by default."""
        return self.execute_flutter('clickElement', finder, _options(timeout=timeout))

    def long_tap(self, finder: Finder, duration_milliseconds: int | None = None, frequency: int | None = None) -> Any:
        """Taps and holds; 1000 ms at 60 Hz by default."""
        return self.execute_flutter(
            'longTap', finder, _options(durationMilliseconds=duration_milliseconds, frequency=frequency)
        )

    def enter_text(self, text: str) -> dict[str, Any]:
        """Enters the text into the focused field. Returns the reply."""
        return self.execute_flutter('enterText', text)

    def set_text_entry_emulation(self, enabled: bool) -> dict[str, Any]:
        """Turns the emulation of the text entry on or off. Returns the reply."""
        return self.execute_flutter('setTextEntryEmulation', enabled)

    def send_text_input_action(self, action: str) -> Any:
        """Sends a `TextInputAction` of Flutter by name (`done`, `next`, `search`, ...); needs Flutter 3.19."""
        return self.execute_flutter('sendTextInputAction', action)

    # scrolling

    def scroll_by(
        self,
        finder: Finder,
        dx: int,
        dy: int,
        duration_milliseconds: int,
        frequency: int | None = None,
    ) -> dict[str, Any]:
        """Scrolls the scrollable by a delta; one of `dx` and `dy` is nonzero. Returns the reply."""
        return self.execute_flutter(
            'scroll',
            finder,
            _options(dx=dx, dy=dy, durationMilliseconds=duration_milliseconds, frequency=frequency),
        )

    def scroll_into_view(self, finder: Finder, alignment: float | None = None, timeout: int | None = None) -> dict[str, Any]:
        """Scrolls an item that is built already into view. Returns the reply."""
        return self.execute_flutter('scrollIntoView', finder, _options(alignment=alignment, timeout=timeout))

    def scroll_until_visible(self, scrollable: Finder, item: Finder, **options: Any) -> dict[str, Any]:
        """Scrolls until the item is built, then into view. Fails with a timeout error when it takes too long.

        Keyword Args:
            dxScroll (int): Horizontal delta of one gesture.
            dyScroll (int): Vertical delta of one gesture; one of `dxScroll` and `dyScroll` is nonzero.
            alignment (float): Alignment of the item in the view, 0 by default.
            durationMilliseconds (int): Duration of one gesture, 100 by default.
            frequency (int): Frequency of the gesture in Hz, 60 by default.
            waitTimeoutMilliseconds (int): The longest the command takes, 60000 by default.
        """
        return self.execute_flutter('scrollUntilVisible', scrollable, {'item': item, **options})

    def scroll_until_tappable(self, scrollable: Finder, item: Finder, **options: Any) -> dict[str, Any]:
        """Like `scroll_until_visible`, until the item can be tapped."""
        return self.execute_flutter('scrollUntilTappable', scrollable, {'item': item, **options})

    # geometry and diagnostics

    def get_center(self, finder: Finder) -> dict[str, float]:
        """The `{dx, dy}` of the center of the element."""
        return self.execute_flutter('getCenter', finder)

    def get_top_left(self, finder: Finder) -> dict[str, float]:
        return self.execute_flutter('getTopLeft', finder)

    def get_top_right(self, finder: Finder) -> dict[str, float]:
        return self.execute_flutter('getTopRight', finder)

    def get_bottom_left(self, finder: Finder) -> dict[str, float]:
        return self.execute_flutter('getBottomLeft', finder)

    def get_bottom_right(self, finder: Finder) -> dict[str, float]:
        return self.execute_flutter('getBottomRight', finder)

    def get_offset(self, finder: Finder, offset_type: OffsetType) -> dict[str, float]:
        return self.execute_flutter('getOffset', finder, {'offsetType': offset_type})

    def get_layer_tree(self, timeout: int | None = None) -> str:
        """The layer tree as text; the app has to be a debug build."""
        return self.execute_flutter('getLayerTree', *_args(timeout))

    def get_render_tree(self) -> str:
        """The render tree as text; the app has to be a debug build."""
        return self.execute_flutter('getRenderTree')

    def get_widget_diagnostics(
        self, finder: Finder, subtree_depth: int | None = None, include_properties: bool | None = None
    ) -> dict[str, Any]:
        """The diagnostics tree of the widget; the app has to be a debug build."""
        return self.execute_flutter(
            'getWidgetDiagnostics',
            finder,
            _options(subtreeDepth=subtree_depth, includeProperties=include_properties),
        )

    def get_render_object_diagnostics(
        self, finder: Finder, subtree_depth: int | None = None, include_properties: bool | None = None
    ) -> dict[str, Any]:
        """The diagnostics tree of the render object; the app has to be a debug build."""
        return self.execute_flutter(
            'getRenderObjectDiagnostics',
            finder,
            _options(subtreeDepth=subtree_depth, includeProperties=include_properties),
        )

    def set_semantics(self, enabled: bool, timeout: int | None = None) -> bool:
        """Turns the semantics on or off. Returns whether the state changed."""
        return self.execute_flutter('setSemantics', *_args(enabled, timeout))

    def get_semantics_id(self, finder: Finder) -> int:
        return self.execute_flutter('getSemanticsId', finder)

    # the VM and the session

    def check_health(self) -> str:
        """`ok` when the driver extension is healthy."""
        return self.execute_flutter('checkHealth')

    def get_vm_service_url(self) -> str | None:
        """The VM service URL in use."""
        return self.execute_flutter('getVMServiceUrl')

    def get_vm_info(self) -> dict[str, Any]:
        return self.execute_flutter('getVMInfo')

    def get_isolate(self, isolate_id: str | None = None) -> dict[str, Any]:
        """The description of the isolate, the current one by default."""
        return self.execute_flutter('getIsolate', *_args(isolate_id))

    def set_isolate_id(self, isolate_id: str) -> dict[str, Any]:
        """Sends the later commands to this isolate. Returns its description."""
        return self.execute_flutter('setIsolateId', isolate_id)

    def clear_timeline(self) -> None:
        self.execute_flutter('clearTimeline')

    def force_gc(self) -> None:
        self.execute_flutter('forceGC')

    def connect_observatory_ws_url(self) -> None:
        """Connects to the VM service again; a lost connection is also restored by the next command."""
        self.execute_flutter('connectObservatoryWsUrl')

    # application extensions

    def request_data(self, message: str) -> dict[str, Any]:
        """Sends a message to the `enableFlutterDriverExtension` handler of the app. Returns the reply."""
        return self.execute_flutter('requestData', message)

    def get_text_with_command_extension(self, params: dict[str, Any]) -> dict[str, Any]:
        """Runs the `getTextWithCommandExtension` extension of the app (`{'findBy': ...}`). Returns the reply."""
        return self.execute_flutter('getTextWithCommandExtension', params)

    def drag_and_drop_with_command_extension(self, params: dict[str, Any]) -> dict[str, Any]:
        """Runs the `dragAndDropWithCommandExtension` extension of the app. Returns the reply."""
        return self.execute_flutter('dragAndDropWithCommandExtension', params)

    def custom_command_extension(self, command: str, args: dict[str, Any] | None = None) -> Any:
        """Runs a command extension that the app registered, and returns its response."""
        return self.execute_flutter('customCommandExtension', {'command': command, 'args': args or {}})
