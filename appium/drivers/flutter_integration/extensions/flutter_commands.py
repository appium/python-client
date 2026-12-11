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

import base64
import os
from typing import Any, Union

from appium.drivers.flutter_integration.extensions.flutter_finder import FlutterFinder
from appium.drivers.flutter_integration.extensions.scroll_directions import ScrollDirection
from appium.webdriver.webdriver import WebDriver
from appium.webdriver.webelement import WebElement

__all__ = ['FlutterCommand']


def _encode_file_to_base64(file_path: str) -> str:
    with open(file_path, 'rb') as file:
        return base64.b64encode(file.read()).decode('utf-8')


class FlutterCommand:
    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver

    # wait commands

    def wait_for_visible(
        self,
        locator: WebElement | FlutterFinder,
        timeout: float | None = None,
    ) -> None:
        """
        Waits for a element to become visible.

        Args:
            locator (Union[WebElement, FlutterFinder]): The element to wait for; can be a WebElement or a FlutterFinder.
            timeout (Optional[float]): Maximum wait time in whole seconds. The Flutter server drops any fractional
                part, so 0.5 becomes 0. Defaults to a predefined timeout if not specified.

        Returns:
            None
        """
        opts: dict[str, Any] = self.__get_locator_options(locator)
        if timeout is not None:
            opts['timeout'] = timeout

        self.execute_flutter_command('waitForVisible', opts)

    def wait_for_invisible(
        self,
        locator: WebElement | FlutterFinder,
        timeout: float | None = None,
    ) -> None:
        """
        Waits for a element to become invisible.

        Args:
            locator (Union[WebElement, FlutterFinder]): The element to wait for; can be a WebElement or a FlutterFinder.
            timeout (Optional[float]): Maximum wait time in whole seconds. The Flutter server drops any fractional
                part, so 0.5 becomes 0. Defaults to a predefined timeout if not specified.

        Returns:
            None:
        """
        opts: dict[str, Any] = self.__get_locator_options(locator)
        if timeout is not None:
            opts['timeout'] = timeout

        self.execute_flutter_command('waitForAbsent', opts)

    # flutter action commands

    def perform_double_click(self, element: WebElement, offset: tuple[int, int] | None = None) -> None:
        """
        Performs a double-click on the given element, with an optional offset.

        Args:
            element (WebElement): The element to double-click on. This parameter is required.
            offset (Optional[Tuple[int, int]]): The x and y offsets from the element to click at. If not specified, the click is performed at the element's center.

        Returns:
            None:
        """
        opts: dict[str, WebElement | dict[str, int]] = {'origin': element}
        if offset is not None:
            opts['offset'] = {'x': offset[0], 'y': offset[1]}
        self.execute_flutter_command('doubleClick', opts)

    def perform_long_press(self, element: WebElement, offset: tuple[int, int] | None = None) -> None:
        """
        Performs a long press on the given element, with an optional offset.

        Args:
            element (WebElement): The element to perform the long press on. This parameter is required.
            offset (Optional[Tuple[int, int]]): The x and y offsets from the element to perform the long press at. If not specified, the long press is performed at the element's center.

        Returns:
            None:
        """
        opts: dict[str, WebElement | dict[str, int]] = {'origin': element}
        if offset is not None:
            opts['offset'] = {'x': offset[0], 'y': offset[1]}
        self.execute_flutter_command('longPress', opts)

    def perform_drag_and_drop(self, source: WebElement, target: WebElement) -> None:
        """
        Performs a drag-and-drop operation from a source element to a target element.

        Args:
            source (WebElement): The element to drag from.
            target (WebElement): The element to drop onto.

        Returns:
            None:
        """
        self.execute_flutter_command('dragAndDrop', {'source': source, 'target': target})

    def scroll_till_visible(
        self,
        scroll_to: FlutterFinder,
        scroll_direction: ScrollDirection = ScrollDirection.DOWN,
        **opts: Any,
    ) -> WebElement:
        """
        Scrolls until the specified element becomes visible.

        Args:
            scroll_to (FlutterFinder): The Flutter element to scroll to.
            scroll_direction (ScrollDirection): The direction to scroll. Defaults to `ScrollDirection.DOWN`.

        KeywordArgs:
                scrollView (FlutterFinder | dict): Finder of the scrollable view. Defaults to the first `Scrollable` widget
                delta (int): delta for the scroll. Default value is 64
                maxScrolls (int): Max times to scroll. Default value is 15
                settleBetweenScrollsTimeout (float): settle timeout in milliseconds. Default value is 5000
                dragDuration (float): time gap between each scroll in milliseconds. Default value is 100

        Returns:
            Webelement: scrolled element
        """
        opts['finder'] = scroll_to.to_dict()
        opts['scrollDirection'] = scroll_direction.value
        if isinstance(opts.get('scrollView'), FlutterFinder):
            opts['scrollView'] = opts['scrollView'].to_dict()
        return self.execute_flutter_command('scrollTillVisible', opts)

    def inject_mock_image(self, value: str) -> str:
        """
        Injects a mock image to the device. The input can be a file path or a base64-encoded string.

        Args:
            value (str): The file path of the image or a base64-encoded string.

        Returns:
            str: Image ID of the injected image.
        """
        base64_encoded_image = _encode_file_to_base64(value) if os.path.isfile(value) else value
        return self.execute_flutter_command('injectImage', {'base64Image': base64_encoded_image})

    def activate_injected_image(self, image_id: str) -> None:
        """
        Activates an injected image with image ID.

        Args:
            image_id (str): The ID of the injected image to activate.

        Returns:
            None:
        """
        self.execute_flutter_command('activateInjectedImage', {'imageId': image_id})

    def get_render_tree(
        self,
        widget_type: str | None = None,
        key: str | None = None,
        text: str | None = None,
    ) -> list[dict | None]:
        """
        Returns the render tree of the root widget.

        Args:
            widget_type (Optional[str]): The type of the widget to primary filter by.
            key (Optional[str]): The key of the widget to filter by.
            text (Optional[str]): The text of the widget to filter by.

        Returns:
            List[Optional[Dict]]: A list of dictionaries or None values representing the render tree.

            The result is a nested list of dictionaries representing each widget and its properties,
            such as type, key, size, attribute, state, visual information, and hierarchy.

            The example widget includes the following code, which is rendered as part of the widget tree:

            .. code-block:: dart

                Semantics(
                    key: const Key('add_activity_semantics'),
                    label: 'add_activity_button',
                    button: true,
                    child: FloatingActionButton.small(
                        key: const Key('add_activity_button'),
                        tooltip: 'add_activity_button',
                        heroTag: 'add',
                        backgroundColor: const Color(0xFF2E2E3A),
                        onPressed: null,
                        child: Icon(
                        Icons.add,
                        size: 16,
                        color: Colors.amber.shade200.withOpacity(0.5),
                        semanticLabel: 'Add icon',
                        ),
                    ),
                )

        Example execute command:

            .. code-block:: python

                >>> flutter_command = FlutterCommand(driver)  # noqa
                >>> flutter_command.get_render_tree(widget_type='Semantics', key='add_activity_semantics')
                output >> [
                            {
                                "type": "Semantics",
                                "elementType": "SingleChildRenderObjectElement",
                                "description": "Semantics-[<'add_activity_semantics'>]",
                                "depth": 0,
                                "key": "[<'add_activity_semantics'>]",
                                "attributes": {
                                    "semanticsLabel": "add_activity_button"
                                },
                                "visual": {},
                                "state": {},
                                "rect": {
                                    "x": 0,
                                    "y": 0,
                                    "width": 48,
                                    "height": 48
                                },
                                "children": [
                                    {
                                        "type": "FloatingActionButton",
                                        "elementType": "StatelessElement",
                                        "description": "FloatingActionButton-[<'add_activity_button'>]",
                                        "depth": 1,
                                        "key": "[<'add_activity_button'>]",
                                        "attributes": {},
                                        "visual": {},
                                        "state": {},
                                        "rect": {
                                            "x": 0,
                                            "y": 0,
                                            "width": 48,
                                            "height": 48
                                        },
                                        "children": [
                                            {...},
                                                "children": [...]
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
        """
        opts = {}
        if widget_type is not None:
            opts['widgetType'] = widget_type
        if key is not None:
            opts['key'] = key
        if text is not None:
            opts['text'] = text

        return self.execute_flutter_command('renderTree', opts)

    def execute_flutter_command(self, scriptName: str, params: dict) -> Any:
        """
        Executes a Flutter command by sending a script and parameters to the flutter integration driver.

        Args:
            scriptName (str): The name of the Flutter command to execute.
                This will be prefixed with 'flutter:' when passed to the driver.
            params (dict): A dictionary of parameters to be passed along with the Flutter command.

        Returns:
            Any: The result of the command execution. The return value depends on the
            specific Flutter command being executed.
        """
        return self.driver.execute_script(f'flutter: {scriptName}', params)

    def __get_locator_options(self, locator: Union[WebElement, 'FlutterFinder']) -> dict[str, dict | WebElement]:
        if isinstance(locator, WebElement):
            return {'element': locator}
        return {'locator': locator.to_dict()}
