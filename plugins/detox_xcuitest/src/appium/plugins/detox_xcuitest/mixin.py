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

from datetime import datetime
from typing import Any, Literal

from appium.protocols.webdriver.can_execute_scripts import CanExecuteScripts
from appium.webdriver.webelement import WebElement

__all__ = ['DetoxXcuitestMixin']

# An element found in the `DETOX` context, or its id
Element = WebElement | str
Direction = Literal['left', 'right', 'up', 'down']
Edge = Literal['left', 'right', 'top', 'bottom']
PinchDirection = Literal['inward', 'outward']
Speed = Literal['fast', 'slow']
Key = Literal['return', 'backspace']


class DetoxXcuitestMixin(CanExecuteScripts):
    """The `mobile: detox*` commands of the Detox XCUITest plugin, for a session that opted in with `appium:detox`.

    They work in the `DETOX` context, with elements found in it. Durations are in milliseconds; `start_x`, `start_y`,
    `end_x` and `end_y` are fractions (0-1) of the size of the element. Unset arguments get the defaults of the plugin.
    """

    def detox_status(self) -> dict[str, Any]:
        """What Detox is waiting for in the app."""
        return self._detox('Status')

    def detox_reload_react_native(self) -> None:
        """Reloads the React Native bundle and waits until it is ready."""
        self._detox('ReloadReactNative')

    def detox_swipe(
        self,
        element: Element,
        direction: Direction,
        *,
        speed: Speed | None = None,
        offset: float | None = None,
        start_x: float | None = None,
        start_y: float | None = None,
    ) -> None:
        """Swipes across the element, `fast` over 0.75 of its size by default."""
        self._detox('Swipe', elementId=element, direction=direction, speed=speed, offset=offset, startX=start_x, startY=start_y)

    def detox_scroll(
        self,
        element: Element,
        pixels: float,
        direction: Direction | None = None,
        *,
        start_x: float | None = None,
        start_y: float | None = None,
    ) -> None:
        """Scrolls the scroll view by `pixels`, `down` by default."""
        self._detox('Scroll', elementId=element, pixels=pixels, direction=direction, startX=start_x, startY=start_y)

    def detox_scroll_to(
        self, element: Element, edge: Edge, *, start_x: float | None = None, start_y: float | None = None
    ) -> None:
        """Scrolls the scroll view to its edge."""
        self._detox('ScrollTo', elementId=element, edge=edge, startX=start_x, startY=start_y)

    def detox_tap(self, element: Element, x: float, y: float) -> None:
        """Taps a point in the coordinates of the element; for a plain tap use `element.click()`."""
        self._detox('Tap', elementId=element, x=x, y=y)

    def detox_multi_tap(self, element: Element, times: int) -> None:
        """Taps the element `times` times in a row, 2 is a double tap."""
        self._detox('MultiTap', elementId=element, times=times)

    def detox_long_press(
        self, element: Element, *, duration: int | None = None, x: float | None = None, y: float | None = None
    ) -> None:
        """Long-presses the element; `x` and `y` are a point in its coordinates and go together."""
        self._detox('LongPress', elementId=element, duration=duration, x=x, y=y)

    def detox_long_press_and_drag(  # noqa: PLR0913
        self,
        element: Element,
        target: Element,
        duration: int,
        *,
        start_x: float | None = None,
        start_y: float | None = None,
        end_x: float | None = None,
        end_y: float | None = None,
        speed: Speed | None = None,
        hold_duration: int | None = None,
    ) -> None:
        """Long-presses the element for `duration`, drags it onto `target` and drops it after `hold_duration`."""
        self._detox(
            'LongPressAndDrag',
            elementId=element,
            targetElementId=target,
            duration=duration,
            startX=start_x,
            startY=start_y,
            endX=end_x,
            endY=end_y,
            speed=speed,
            holdDuration=hold_duration,
        )

    def detox_pinch(self, element: Element, scale: float, *, speed: Speed | None = None, angle: float | None = None) -> None:
        """Pinches the element: a `scale` below 1 zooms out, above 1 zooms in. `angle` is in radians."""
        self._detox('Pinch', elementId=element, scale=scale, speed=speed, angle=angle)

    def detox_pinch_with_angle(
        self, element: Element, direction: PinchDirection, *, speed: Speed | None = None, angle: float | None = None
    ) -> None:
        """Pinches the element inward or outward, `slow` by default. `angle` is in radians."""
        self._detox('PinchWithAngle', elementId=element, direction=direction, speed=speed, angle=angle)

    def detox_tap_key(self, element: Element, key: Key) -> None:
        """Taps a key of the keyboard of a text input."""
        self._detox('TapKey', elementId=element, key=key)

    def detox_replace_text(self, element: Element, text: str) -> None:
        """Replaces the whole text of a text input without typing it."""
        self._detox('ReplaceText', elementId=element, text=text)

    def detox_adjust_slider(self, element: Element, position: float) -> None:
        """Moves a `UISlider` to `position`, from 0 (minimum) to 1 (maximum)."""
        self._detox('AdjustSlider', elementId=element, position=position)

    def detox_set_picker_column(self, element: Element, column: int, value: str) -> None:
        """Selects the value with the title `value` in the wheel `column` (from 0) of a `UIPickerView`."""
        self._detox('SetPickerColumn', elementId=element, column=column, value=value)

    def detox_set_date_picker(self, element: Element, date: datetime | str) -> None:
        """Sets a `UIDatePicker`.

        Args:
            element: The date picker.
            date: A timezone-aware `datetime`, or an ISO 8601 string with seconds and a zone.

        Raises:
            ValueError: The `datetime` has no timezone.
        """
        if isinstance(date, datetime):
            if date.utcoffset() is None:
                raise ValueError('The date must be timezone-aware')
            date = date.isoformat(timespec='seconds')
        self._detox('SetDatePicker', elementId=element, date=date)

    def _detox(self, name: str, **args: Any) -> Any:
        script = f'mobile: detox{name}'
        return self.execute_script(script, {k: v for k, v in args.items() if v is not None})
