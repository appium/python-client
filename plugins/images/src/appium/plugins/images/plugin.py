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

from typing import Generic, TypeVar

from appium.protocols.webdriver.can_add_commands import CanAddCommands
from appium.webdriver.clash_policy import ClashPolicy

from .mixin import COMPARE_IMAGES, COMPARE_IMAGES_ROUTE, ImagesMixin

__all__ = ['ImagesPlugin']

D = TypeVar('D', bound=CanAddCommands)


class ImagesPlugin(ImagesMixin, Generic[D]):
    """Client of the Appium images plugin wrapping any driver.

    Usage:
        | images = ImagesPlugin(driver)
        | images.get_images_similarity(first_b64, second_b64)
        | images.driver.find_element(ImagesBy.IMAGE, template_b64)
    """

    def __init__(self, driver: D, clash_policy: ClashPolicy = ClashPolicy.FAIL) -> None:
        self.driver = driver
        driver.add_commands({COMPARE_IMAGES: COMPARE_IMAGES_ROUTE}, clash_policy)

    @property
    def command_executor(self):  # type: ignore[override]
        return self.driver.command_executor

    def execute(self, driver_command: str, params: dict | None = None) -> dict:
        return self.driver.execute(driver_command, params)

    def _add_commands(self) -> None:
        """Commands are registered in the constructor."""
