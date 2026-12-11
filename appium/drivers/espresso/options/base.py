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


from appium.options.common.automation_name_option import AUTOMATION_NAME
from appium.options.common.base import PLATFORM_NAME, AppiumOptions

from .activity_options_option import ActivityOptionsOption
from .adb.adb_exec_timeout_option import AdbExecTimeoutOption
from .adb.adb_port_option import AdbPortOption
from .adb.allow_delay_adb_option import AllowDelayAdbOption
from .adb.build_tools_version_option import BuildToolsVersionOption
from .adb.clear_device_logs_on_start_option import ClearDeviceLogsOnStartOption
from .adb.ignore_hidden_api_policy_error_option import IgnoreHiddenApiPolicyErrorOption
from .adb.logcat_filter_specs_option import LogcatFilterSpecsOption
from .adb.logcat_format_option import LogcatFormatOption
from .adb.mock_location_app_option import MockLocationAppOption
from .adb.remote_adb_host_option import RemoteAdbHostOption
from .adb.skip_logcat_capture_option import SkipLogcatCaptureOption
from .adb.suppress_kill_server_option import SuppressKillServerOption
from .app.allow_test_packages_option import AllowTestPackagesOption
from .app.android_install_timeout_option import AndroidInstallTimeoutOption
from .app.app_activity_option import AppActivityOption
from .app.app_package_option import AppPackageOption
from .app.app_wait_activity_option import AppWaitActivityOption
from .app.app_wait_duration_option import AppWaitDurationOption
from .app.app_wait_for_launch_option import AppWaitForLaunchOption
from .app.app_wait_package_option import AppWaitPackageOption
from .app.auto_grant_premissions_option import AutoGrantPermissionsOption
from .app.enforce_app_install_option import EnforceAppInstallOption
from .app.intent_action_option import IntentActionOption
from .app.intent_category_option import IntentCategoryOption
from .app.intent_flags_option import IntentFlagsOption
from .app.optional_intent_arguments_option import OptionalIntentArgumentsOption
from .app.remote_apps_cache_limit_option import RemoteAppsCacheLimitOption
from .app.uninstall_other_packages_option import UninstallOtherPackagesOption
from .app_locale_option import AppLocaleOption
from .app_option import AppOption
from .auto_web_view_option import AutoWebViewOption
from .avd.avd_args_option import AvdArgsOption
from .avd.avd_env_option import AvdEnvOption
from .avd.avd_launch_timeout_option import AvdLaunchTimeoutOption
from .avd.avd_option import AvdOption
from .avd.avd_ready_timeout_option import AvdReadyTimeoutOption
from .avd.gps_enabled_option import GpsEnabledOption
from .avd.network_speed_option import NetworkSpeedOption
from .clear_system_files_option import ClearSystemFilesOption
from .context.auto_webview_timeout_option import AutoWebviewTimeoutOption
from .context.chrome_logging_prefs_option import ChromeLoggingPrefsOption
from .context.chrome_options_option import ChromeOptionsOption
from .context.chromedriver_args_option import ChromedriverArgsOption
from .context.chromedriver_chrome_mapping_file_option import (
    ChromedriverChromeMappingFileOption,
)
from .context.chromedriver_disable_build_check_option import (
    ChromedriverDisableBuildCheckOption,
)
from .context.chromedriver_executable_dir_option import ChromedriverExecutableDirOption
from .context.chromedriver_executable_option import ChromedriverExecutableOption
from .context.chromedriver_port_option import ChromedriverPortOption
from .context.chromedriver_ports_option import ChromedriverPortsOption
from .context.chromedriver_use_system_executable_option import (
    ChromedriverUseSystemExecutableOption,
)
from .context.ensure_webviews_have_pages_option import EnsureWebviewsHavePagesOption
from .context.extract_chrome_android_package_from_context_name_option import (
    ExtractChromeAndroidPackageFromContextNameOption,
)
from .context.native_web_screenshot_option import NativeWebScreenshotOption
from .context.recreate_chrome_driver_sessions_option import (
    RecreateChromeDriverSessionsOption,
)
from .context.show_chromedriver_log_option import ShowChromedriverLogOption
from .context.webview_devtools_port_option import WebviewDevtoolsPortOption
from .device_name_option import DeviceNameOption
from .disable_window_animation_option import DisableWindowAnimationOption
from .enable_performance_logging_option import EnablePerformanceLoggingOption
from .espresso_build_config_option import EspressoBuildConfigOption
from .espresso_server_launch_timeout_option import EspressoServerLaunchTimeoutOption
from .force_espresso_rebuild_option import ForceEspressoRebuildOption
from .intent_options_option import IntentOptionsOption
from .is_headless_option import IsHeadlessOption
from .language_option import LanguageOption
from .locale_option import LocaleOption
from .localization.locale_script_option import LocaleScriptOption
from .locking.skip_unlock_option import SkipUnlockOption
from .locking.unlock_key_option import UnlockKeyOption
from .locking.unlock_strategy_option import UnlockStrategyOption
from .locking.unlock_success_timeout_option import UnlockSuccessTimeoutOption
from .locking.unlock_type_option import UnlockTypeOption
from .orientation_option import OrientationOption
from .other.disable_suppress_accessibility_service_option import (
    DisableSuppressAccessibilityServiceOption,
)
from .other.user_profile_option import UserProfileOption
from .other_apps_option import OtherAppsOption
from .platform_version_option import PlatformVersionOption
from .show_gradle_log_option import ShowGradleLogOption
from .signing.key_alias_option import KeyAliasOption
from .signing.key_password_option import KeyPasswordOption
from .signing.keystore_password_option import KeystorePasswordOption
from .signing.keystore_path_option import KeystorePathOption
from .signing.no_sign_option import NoSignOption
from .signing.use_keystore_option import UseKeystoreOption
from .skip_device_initialization_option import SkipDeviceInitializationOption
from .skip_server_installation_option import SkipServerInstallationOption
from .system_port_option import SystemPortOption
from .udid_option import UdidOption

__all__ = ['EspressoOptions']


class EspressoOptions(
    AppiumOptions,
    AppOption,
    OrientationOption,
    UdidOption,
    LanguageOption,
    LocaleOption,
    IsHeadlessOption,
    AutoWebViewOption,
    DeviceNameOption,
    ClearSystemFilesOption,
    EnablePerformanceLoggingOption,
    OtherAppsOption,
    SystemPortOption,
    AppPackageOption,
    AppActivityOption,
    AppWaitActivityOption,
    AppWaitPackageOption,
    AppWaitDurationOption,
    AndroidInstallTimeoutOption,
    AppWaitForLaunchOption,
    IntentCategoryOption,
    IntentActionOption,
    IntentFlagsOption,
    OptionalIntentArgumentsOption,
    AutoGrantPermissionsOption,
    UninstallOtherPackagesOption,
    AllowTestPackagesOption,
    RemoteAppsCacheLimitOption,
    EnforceAppInstallOption,
    LocaleScriptOption,
    AdbPortOption,
    PlatformVersionOption,
    RemoteAdbHostOption,
    AdbExecTimeoutOption,
    ClearDeviceLogsOnStartOption,
    BuildToolsVersionOption,
    SkipLogcatCaptureOption,
    SuppressKillServerOption,
    IgnoreHiddenApiPolicyErrorOption,
    MockLocationAppOption,
    LogcatFormatOption,
    LogcatFilterSpecsOption,
    AllowDelayAdbOption,
    AvdOption,
    AvdLaunchTimeoutOption,
    AvdReadyTimeoutOption,
    AvdArgsOption,
    AvdEnvOption,
    NetworkSpeedOption,
    GpsEnabledOption,
    UseKeystoreOption,
    KeystorePathOption,
    KeystorePasswordOption,
    KeyAliasOption,
    KeyPasswordOption,
    NoSignOption,
    SkipUnlockOption,
    UnlockKeyOption,
    UnlockStrategyOption,
    UnlockSuccessTimeoutOption,
    UnlockTypeOption,
    AutoWebviewTimeoutOption,
    ChromeLoggingPrefsOption,
    ChromeOptionsOption,
    ChromedriverArgsOption,
    ChromedriverChromeMappingFileOption,
    ChromedriverDisableBuildCheckOption,
    ChromedriverExecutableDirOption,
    ChromedriverExecutableOption,
    ChromedriverPortOption,
    ChromedriverPortsOption,
    ChromedriverUseSystemExecutableOption,
    EnsureWebviewsHavePagesOption,
    ExtractChromeAndroidPackageFromContextNameOption,
    NativeWebScreenshotOption,
    RecreateChromeDriverSessionsOption,
    ShowChromedriverLogOption,
    WebviewDevtoolsPortOption,
    DisableSuppressAccessibilityServiceOption,
    UserProfileOption,
    EspressoBuildConfigOption,
    EspressoServerLaunchTimeoutOption,
    ForceEspressoRebuildOption,
    ShowGradleLogOption,
    DisableWindowAnimationOption,
    SkipDeviceInitializationOption,
    SkipServerInstallationOption,
    IntentOptionsOption,
    ActivityOptionsOption,
    AppLocaleOption,
):
    @property
    def default_capabilities(self) -> dict:
        return {
            AUTOMATION_NAME: 'Espresso',
            PLATFORM_NAME: 'Android',
        }
