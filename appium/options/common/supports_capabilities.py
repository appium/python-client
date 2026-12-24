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

from datetime import timedelta
from typing import Any, Protocol, TypeVar

T = TypeVar('T')


def timedelta_to_ms(value: timedelta) -> int:
    """The duration in whole milliseconds, rounded to the nearest one.

    The division of two timedeltas works on their microseconds, so it is exact, unlike
    value.total_seconds() * 1000: 32.3 seconds is 32.299999999999997 as a float.
    """
    return round(value / timedelta(milliseconds=1))


class SupportsCapabilities(Protocol):
    def set_capability(self: T, name: str, value: Any) -> T: ...

    def get_capability(self: T, name: str) -> Any: ...
