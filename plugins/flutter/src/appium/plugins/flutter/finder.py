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
import binascii
import json
from typing import Any
from urllib.parse import quote

from appium.webdriver.webelement import WebElement

__all__ = ['FlutterElement', 'FlutterFinder', 'flutter_element']


class FlutterFinder:
    """Builds the finder ids of the Flutter driver extension.

    A finder is a base64 string. It is an argument of the `flutter:` scripts and, in the `FLUTTER` context, the id of an
    element (see `flutter_element`). The ids are the same as the ones of the `Appium-Flutter-Finder` package.
    """

    def by_value_key(self, key: str | int) -> str:
        return self._serialize(
            {
                'finderType': 'ByValueKey',
                'keyValueString': key,
                'keyValueType': 'String' if isinstance(key, str) else 'int',
            }
        )

    def by_text(self, text: str) -> str:
        return self._serialize({'finderType': 'ByText', 'text': text})

    def by_type(self, type_: str) -> str:
        return self._serialize({'finderType': 'ByType', 'type': type_})

    def by_tooltip(self, text: str) -> str:
        return self._serialize({'finderType': 'ByTooltipMessage', 'text': text})

    def by_semantics_label(self, label: str, is_reg_exp: bool = False) -> str:
        return self._serialize({'finderType': 'BySemanticsLabel', 'isRegExp': is_reg_exp, 'label': label})

    def page_back(self) -> str:
        return self._serialize({'finderType': 'PageBack'})

    def by_ancestor(self, of: str, matching: str, match_root: bool = False, first_match_only: bool = False) -> str:
        """Finds an ancestor of the `of` finder that is found by the `matching` finder."""
        return self._relative('Ancestor', of, matching, match_root, first_match_only)

    def by_descendant(self, of: str, matching: str, match_root: bool = False, first_match_only: bool = False) -> str:
        """Finds a descendant of the `of` finder that is found by the `matching` finder."""
        return self._relative('Descendant', of, matching, match_root, first_match_only)

    def _relative(self, finder_type: str, of: str, matching: str, match_root: bool, first_match_only: bool) -> str:
        return self._serialize(
            {
                'finderType': finder_type,
                'matchRoot': str(match_root).lower(),
                'firstMatchOnly': str(first_match_only).lower(),
                'of': json.dumps(self._stringify(self._parse(of)), separators=(',', ':')),
                'matching': json.dumps(self._stringify(self._parse(matching)), separators=(',', ':')),
            }
        )

    @staticmethod
    def _stringify(finder: dict[str, Any]) -> dict[str, str]:
        """Flutter reads the nested finders as `Map<String, String>`: booleans are `'true'` or `'false'`."""
        return {k: str(v).lower() if isinstance(v, bool) else str(v) for k, v in finder.items()}

    @staticmethod
    def _parse(finder: str) -> dict[str, Any]:
        try:
            return json.loads(base64.b64decode(finder).decode('utf-8'))
        except (TypeError, ValueError, binascii.Error) as e:
            raise ValueError(f'Not a Flutter finder id: {finder!r}') from e

    @staticmethod
    def _serialize(finder: dict[str, Any]) -> str:
        return base64.b64encode(json.dumps(finder, separators=(',', ':')).encode('utf-8')).decode('utf-8')


class FlutterElement(WebElement):
    """The element of a finder: its id in the URL is percent-encoded, as base64 can contain `/`."""

    def _execute(self, command: str, params: dict | None = None) -> Any:
        params = dict(params or {})
        params['id'] = quote(self._id, safe='+=')
        return self._parent.execute(command, params)


def flutter_element(driver: Any, finder: str) -> WebElement:
    """The element of a finder in the `FLUTTER` context: it has `click`, `text`, `send_keys` and `clear`.

    There is no find call, the finder is the id of the element.

    Args:
        driver: The driver of the session.
        finder: A finder id, for example `FlutterFinder().by_value_key('increment')`.
    """
    return FlutterElement(driver, finder)
