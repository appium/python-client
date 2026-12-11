#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import httpretty

from drivers.xcuitest.tests.helper import ios_w3c_driver
from test.unit.helper.test_helper import appium_command, get_httpretty_request_body


class TestWebDriverScreenRecordIOS:
    @httpretty.activate
    def test_start_recording_screen(self):
        driver = ios_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/appium/start_recording_screen'),
        )
        assert driver.start_recording_screen(user='userA', password='12345') is None

        d = get_httpretty_request_body(httpretty.last_request())
        assert d['options']['user'] == 'userA'
        assert d['options']['pass'] == '12345'
        assert 'password' not in d['options']
