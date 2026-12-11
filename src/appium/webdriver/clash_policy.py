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

from enum import Enum

__all__ = ['ClashPolicy']


class ClashPolicy(Enum):
    """What to do when a command or a driver method name is already taken."""

    FAIL = 'fail'
    """Raise an error (default)."""
    KEEP_EXISTING = 'keep_existing'
    """Silently keep the existing definition."""
    REPLACE = 'replace'
    """Replace the existing definition."""
