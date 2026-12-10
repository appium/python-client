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

import importlib
import inspect
import pkgutil
import types
from datetime import timedelta
from pathlib import Path
from typing import Any, Union, get_args, get_origin, get_type_hints

import pytest

import appium.options as options_pkg
from appium.options.android import EspressoOptions
from appium.options.common.base import APPIUM_PREFIX, AppiumOptions
from appium.options.gecko import GeckoOptions
from appium.options.ios import SafariOptions, XCUITestOptions
from appium.options.mac import Mac2Options
from appium.options.windows import WincoreOptions, WindowsOptions

# Explicit expected W3C wire keys for every public Option mixin class so a typo
# in a module-level capability constant cannot silently pass both setter and test.
EXPECTED_OPTION_WIRE_KEYS: dict[str, str] = {
    'appium.options.android.common.adb.adb_exec_timeout_option.AdbExecTimeoutOption': 'appium:adbExecTimeout',
    'appium.options.android.common.adb.adb_port_option.AdbPortOption': 'appium:adbPort',
    'appium.options.android.common.adb.allow_delay_adb_option.AllowDelayAdbOption': 'appium:allowDelayAdb',
    'appium.options.android.common.adb.build_tools_version_option.BuildToolsVersionOption': 'appium:buildToolsVersion',
    'appium.options.android.common.adb.clear_device_logs_on_start_option.ClearDeviceLogsOnStartOption': 'appium:clearDeviceLogsOnStart',
    'appium.options.android.common.adb.ignore_hidden_api_policy_error_option.IgnoreHiddenApiPolicyErrorOption': 'appium:ignoreHiddenApiPolicyError',
    'appium.options.android.common.adb.logcat_filter_specs_option.LogcatFilterSpecsOption': 'appium:logcatFilterSpecs',
    'appium.options.android.common.adb.logcat_format_option.LogcatFormatOption': 'appium:logcatFormat',
    'appium.options.android.common.adb.mock_location_app_option.MockLocationAppOption': 'appium:mockLocationApp',
    'appium.options.android.common.adb.remote_adb_host_option.RemoteAdbHostOption': 'appium:remoteAdbHost',
    'appium.options.android.common.adb.skip_logcat_capture_option.SkipLogcatCaptureOption': 'appium:skipLogcatCapture',
    'appium.options.android.common.adb.suppress_kill_server_option.SuppressKillServerOption': 'appium:suppressKillServer',
    'appium.options.android.common.app.allow_test_packages_option.AllowTestPackagesOption': 'appium:allowTestPackages',
    'appium.options.android.common.app.android_install_timeout_option.AndroidInstallTimeoutOption': 'appium:androidInstallTimeout',
    'appium.options.android.common.app.app_activity_option.AppActivityOption': 'appium:appActivity',
    'appium.options.android.common.app.app_package_option.AppPackageOption': 'appium:appPackage',
    'appium.options.android.common.app.app_wait_activity_option.AppWaitActivityOption': 'appium:appWaitActivity',
    'appium.options.android.common.app.app_wait_duration_option.AppWaitDurationOption': 'appium:appWaitDuration',
    'appium.options.android.common.app.app_wait_for_launch_option.AppWaitForLaunchOption': 'appium:appWaitForLaunch',
    'appium.options.android.common.app.app_wait_package_option.AppWaitPackageOption': 'appium:appWaitPackage',
    'appium.options.android.common.app.auto_grant_premissions_option.AutoGrantPermissionsOption': 'appium:autoGrantPermissions',
    'appium.options.android.common.app.enforce_app_install_option.EnforceAppInstallOption': 'appium:enforceAppInstall',
    'appium.options.android.common.app.intent_action_option.IntentActionOption': 'appium:intentAction',
    'appium.options.android.common.app.intent_category_option.IntentCategoryOption': 'appium:intentCategory',
    'appium.options.android.common.app.intent_flags_option.IntentFlagsOption': 'appium:intentFlags',
    'appium.options.android.common.app.optional_intent_arguments_option.OptionalIntentArgumentsOption': 'appium:optionalIntentArguments',
    'appium.options.android.common.app.remote_apps_cache_limit_option.RemoteAppsCacheLimitOption': 'appium:remoteAppsCacheLimit',
    'appium.options.android.common.app.uninstall_other_packages_option.UninstallOtherPackagesOption': 'appium:uninstallOtherPackages',
    'appium.options.android.common.avd.avd_args_option.AvdArgsOption': 'appium:avdArgs',
    'appium.options.android.common.avd.avd_env_option.AvdEnvOption': 'appium:avdEnv',
    'appium.options.android.common.avd.avd_launch_timeout_option.AvdLaunchTimeoutOption': 'appium:avdLaunchTimeout',
    'appium.options.android.common.avd.avd_option.AvdOption': 'appium:avd',
    'appium.options.android.common.avd.avd_ready_timeout_option.AvdReadyTimeoutOption': 'appium:avdReadyTimeout',
    'appium.options.android.common.avd.gps_enabled_option.GpsEnabledOption': 'appium:gpsEnabled',
    'appium.options.android.common.avd.network_speed_option.NetworkSpeedOption': 'appium:networkSpeed',
    'appium.options.android.common.context.auto_webview_timeout_option.AutoWebviewTimeoutOption': 'appium:autoWebviewTimeout',
    'appium.options.android.common.context.chrome_logging_prefs_option.ChromeLoggingPrefsOption': 'appium:chromeLoggingPrefs',
    'appium.options.android.common.context.chrome_options_option.ChromeOptionsOption': 'appium:chromeOptions',
    'appium.options.android.common.context.chromedriver_args_option.ChromedriverArgsOption': 'appium:chromedriverArgs',
    'appium.options.android.common.context.chromedriver_chrome_mapping_file_option.ChromedriverChromeMappingFileOption': 'appium:chromedriverChromeMappingFile',
    'appium.options.android.common.context.chromedriver_disable_build_check_option.ChromedriverDisableBuildCheckOption': 'appium:chromedriverDisableBuildCheck',
    'appium.options.android.common.context.chromedriver_executable_dir_option.ChromedriverExecutableDirOption': 'appium:chromedriverExecutableDir',
    'appium.options.android.common.context.chromedriver_executable_option.ChromedriverExecutableOption': 'appium:chromedriverExecutable',
    'appium.options.android.common.context.chromedriver_port_option.ChromedriverPortOption': 'appium:chromedriverPort',
    'appium.options.android.common.context.chromedriver_ports_option.ChromedriverPortsOption': 'appium:chromedriverPorts',
    'appium.options.android.common.context.chromedriver_use_system_executable_option.ChromedriverUseSystemExecutableOption': 'appium:chromedriverUseSystemExecutable',
    'appium.options.android.common.context.ensure_webviews_have_pages_option.EnsureWebviewsHavePagesOption': 'appium:ensureWebviewsHavePages',
    'appium.options.android.common.context.extract_chrome_android_package_from_context_name_option.ExtractChromeAndroidPackageFromContextNameOption': 'appium:extractChromeAndroidPackageFromContextName',
    'appium.options.android.common.context.native_web_screenshot_option.NativeWebScreenshotOption': 'appium:nativeWebScreenshot',
    'appium.options.android.common.context.recreate_chrome_driver_sessions_option.RecreateChromeDriverSessionsOption': 'appium:recreateChromeDriverSessions',
    'appium.options.android.common.context.show_chromedriver_log_option.ShowChromedriverLogOption': 'appium:showChromedriverLog',
    'appium.options.android.common.context.webview_devtools_port_option.WebviewDevtoolsPortOption': 'appium:webviewDevtoolsPort',
    'appium.options.android.common.localization.locale_script_option.LocaleScriptOption': 'appium:localeScript',
    'appium.options.android.common.locking.skip_unlock_option.SkipUnlockOption': 'appium:skipUnlock',
    'appium.options.android.common.locking.unlock_key_option.UnlockKeyOption': 'appium:unlockKey',
    'appium.options.android.common.locking.unlock_strategy_option.UnlockStrategyOption': 'appium:unlockStrategy',
    'appium.options.android.common.locking.unlock_success_timeout_option.UnlockSuccessTimeoutOption': 'appium:unlockSuccessTimeout',
    'appium.options.android.common.locking.unlock_type_option.UnlockTypeOption': 'appium:unlockType',
    'appium.options.android.common.mjpeg.mjpeg_screenshot_url_option.MjpegScreenshotUrlOption': 'appium:mjpegScreenshotUrl',
    'appium.options.android.common.other.disable_suppress_accessibility_service_option.DisableSuppressAccessibilityServiceOption': 'appium:disableSuppressAccessibilityService',
    'appium.options.android.common.other.user_profile_option.UserProfileOption': 'appium:userProfile',
    'appium.options.android.common.signing.key_alias_option.KeyAliasOption': 'appium:keyAlias',
    'appium.options.android.common.signing.key_password_option.KeyPasswordOption': 'appium:keyPassword',
    'appium.options.android.common.signing.keystore_password_option.KeystorePasswordOption': 'appium:keystorePassword',
    'appium.options.android.common.signing.keystore_path_option.KeystorePathOption': 'appium:keystorePath',
    'appium.options.android.common.signing.no_sign_option.NoSignOption': 'appium:noSign',
    'appium.options.android.common.signing.use_keystore_option.UseKeystoreOption': 'appium:useKeystore',
    'appium.options.android.espresso.activity_options_option.ActivityOptionsOption': 'appium:activityOptions',
    'appium.options.android.espresso.app_locale_option.AppLocaleOption': 'appium:appLocale',
    'appium.options.android.espresso.espresso_build_config_option.EspressoBuildConfigOption': 'appium:espressoBuildConfig',
    'appium.options.android.espresso.espresso_server_launch_timeout_option.EspressoServerLaunchTimeoutOption': 'appium:espressoServerLaunchTimeout',
    'appium.options.android.espresso.force_espresso_rebuild_option.ForceEspressoRebuildOption': 'appium:forceEspressoRebuild',
    'appium.options.android.espresso.intent_options_option.IntentOptionsOption': 'appium:intentOptions',
    'appium.options.android.espresso.show_gradle_log_option.ShowGradleLogOption': 'appium:showGradleLog',
    'appium.options.android.uiautomator2.disable_window_animation_option.DisableWindowAnimationOption': 'appium:disableWindowAnimation',
    'appium.options.android.uiautomator2.mjpeg_server_port_option.MjpegServerPortOption': 'appium:mjpegServerPort',
    'appium.options.android.uiautomator2.skip_device_initialization_option.SkipDeviceInitializationOption': 'appium:skipDeviceInitialization',
    'appium.options.android.uiautomator2.skip_server_installation_option.SkipServerInstallationOption': 'appium:skipServerInstallation',
    'appium.options.android.uiautomator2.uiautomator2_server_install_timeout_option.Uiautomator2ServerInstallTimeoutOption': 'appium:uiautomator2ServerInstallTimeout',
    'appium.options.android.uiautomator2.uiautomator2_server_launch_timeout_option.Uiautomator2ServerLaunchTimeoutOption': 'appium:uiautomator2ServerLaunchTimeout',
    'appium.options.android.uiautomator2.uiautomator2_server_read_timeout_option.Uiautomator2ServerReadTimeoutOption': 'appium:uiautomator2ServerReadTimeout',
    'appium.options.common.app_option.AppOption': 'appium:app',
    'appium.options.common.auto_web_view_option.AutoWebViewOption': 'appium:autoWebview',
    'appium.options.common.automation_name_option.AutomationNameOption': 'appium:automationName',
    'appium.options.common.browser_name_option.BrowserNameOption': 'browserName',
    'appium.options.common.bundle_id_option.BundleIdOption': 'appium:bundleId',
    'appium.options.common.clear_system_files_option.ClearSystemFilesOption': 'appium:clearSystemFiles',
    'appium.options.common.device_name_option.DeviceNameOption': 'appium:deviceName',
    'appium.options.common.enable_performance_logging_option.EnablePerformanceLoggingOption': 'appium:enablePerformanceLogging',
    'appium.options.common.event_timings_option.EventTimingsOption': 'appium:eventTimings',
    'appium.options.common.full_reset_option.FullResetOption': 'appium:fullReset',
    'appium.options.common.is_headless_option.IsHeadlessOption': 'appium:isHeadless',
    'appium.options.common.language_option.LanguageOption': 'appium:language',
    'appium.options.common.locale_option.LocaleOption': 'appium:locale',
    'appium.options.common.new_command_timeout_option.NewCommandTimeoutOption': 'appium:newCommandTimeout',
    'appium.options.common.no_reset_option.NoResetOption': 'appium:noReset',
    'appium.options.common.orientation_option.OrientationOption': 'appium:orientation',
    'appium.options.common.other_apps_option.OtherAppsOption': 'appium:otherApps',
    'appium.options.common.platform_version_option.PlatformVersionOption': 'appium:platformVersion',
    'appium.options.common.postrun_option.PostrunOption': 'appium:postrun',
    'appium.options.common.prerun_option.PrerunOption': 'appium:prerun',
    'appium.options.common.print_page_source_on_find_failure_option.PrintPageSourceOnFindFailureOption': 'appium:printPageSourceOnFindFailure',
    'appium.options.common.skip_log_capture_option.SkipLogCaptureOption': 'appium:skipLogCapture',
    'appium.options.common.system_host_option.SystemHostOption': 'appium:systemHost',
    'appium.options.common.system_port_option.SystemPortOption': 'appium:systemPort',
    'appium.options.common.udid_option.UdidOption': 'appium:udid',
    'appium.options.flutter_integration.flutter_element_wait_timeout_option.FlutterElementWaitTimeOutOption': 'appium:flutterElementWaitTimeout',
    'appium.options.flutter_integration.flutter_enable_mock_camera_option.FlutterEnableMockCameraOption': 'appium:flutterEnableMockCamera',
    'appium.options.flutter_integration.flutter_server_launch_timeout_option.FlutterServerLaunchTimeOutOption': 'appium:flutterServerLaunchTimeout',
    'appium.options.flutter_integration.flutter_system_port_option.FlutterSystemPortOption': 'appium:flutterSystemPort',
    'appium.options.gecko.android_storage_option.AndroidStorageOption': 'appium:androidStorage',
    'appium.options.gecko.firefox_options_option.FirefoxOptionsOption': 'moz:firefoxOptions',
    'appium.options.gecko.marionette_port_option.MarionettePortOption': 'appium:marionettePort',
    'appium.options.gecko.verbosity_option.VerbosityOption': 'appium:verbosity',
    'appium.options.ios.safari.automatic_inspection_option.AutomaticInspectionOption': 'safari:automaticInspection',
    'appium.options.ios.safari.automatic_profiling_option.AutomaticProfilingOption': 'safari:automaticProfiling',
    'appium.options.ios.safari.device_name_option.DeviceNameOption': 'safari:deviceName',
    'appium.options.ios.safari.device_type_option.DeviceTypeOption': 'safari:deviceType',
    'appium.options.ios.safari.device_udid_option.DeviceUdidOption': 'safari:deviceUDID',
    'appium.options.ios.safari.platform_build_version_option.PlatformBuildVersionOption': 'safari:platformBuildVersion',
    'appium.options.ios.safari.platform_version_option.PlatformVersionOption': 'safari:platformVersion',
    'appium.options.ios.safari.use_simulator_option.UseSimulatorOption': 'safari:useSimulator',
    'appium.options.ios.safari.webkit_webrtc_option.WebkitWebrtcOption': 'webkit:WebRTC',
    'appium.options.ios.xcuitest.app.app_install_strategy_option.AppInstallStrategyOption': 'appium:appInstallStrategy',
    'appium.options.ios.xcuitest.app.app_push_timeout_option.AppPushTimeoutOption': 'appium:appPushTimeout',
    'appium.options.ios.xcuitest.app.localizable_strings_dir_option.LocalizableStringsDirOption': 'appium:localizableStringsDir',
    'appium.options.ios.xcuitest.general.include_device_caps_to_session_info_option.IncludeDeviceCapsToSessionInfoOption': 'appium:includeDeviceCapsToSessionInfo',
    'appium.options.ios.xcuitest.general.reset_location_service_option.ResetLocationServiceOption': 'appium:resetLocationService',
    'appium.options.ios.xcuitest.other.command_timeouts_option.CommandTimeoutsOption': 'appium:commandTimeouts',
    'appium.options.ios.xcuitest.other.launch_with_idb_option.LaunchWithIdbOption': 'appium:launchWithIDB',
    'appium.options.ios.xcuitest.other.show_ios_log_option.ShowIosLogOption': 'appium:showIOSLog',
    'appium.options.ios.xcuitest.other.use_json_source_option.UseJsonSourceOption': 'appium:useJSONSource',
    'appium.options.ios.xcuitest.simulator.calendar_access_authorized_option.CalendarAccessAuthorizedOption': 'appium:calendarAccessAuthorized',
    'appium.options.ios.xcuitest.simulator.calendar_format_option.CalendarFormatOption': 'appium:calendarFormat',
    'appium.options.ios.xcuitest.simulator.connect_hardware_keyboard_option.ConnectHardwareKeyboardOption': 'appium:connectHardwareKeyboard',
    'appium.options.ios.xcuitest.simulator.custom_ssl_cert_option.CustomSslCertOption': 'appium:customSSLCert',
    'appium.options.ios.xcuitest.simulator.enforce_fresh_simulator_creation_option.EnforceFreshSimulatorCreationOption': 'appium:enforceFreshSimulatorCreation',
    'appium.options.ios.xcuitest.simulator.force_simulator_software_keyboard_presence_option.ForceSimulatorSoftwareKeyboardPresenceOption': 'appium:forceSimulatorSoftwareKeyboardPresence',
    'appium.options.ios.xcuitest.simulator.ios_simulator_logs_predicate_option.IosSimulatorLogsPredicateOption': 'appium:iosSimulatorLogsPredicate',
    'appium.options.ios.xcuitest.simulator.keep_key_chains_option.KeepKeyChainsOption': 'appium:keepKeyChains',
    'appium.options.ios.xcuitest.simulator.keychains_exclude_patterns_option.KeychainsExcludePatternsOption': 'appium:keychainsExcludePatterns',
    'appium.options.ios.xcuitest.simulator.permissions_option.PermissionsOption': 'appium:permissions',
    'appium.options.ios.xcuitest.simulator.reduce_motion_option.ReduceMotionOption': 'appium:reduceMotion',
    'appium.options.ios.xcuitest.simulator.reset_on_session_start_only_option.ResetOnSessionStartOnlyOption': 'appium:resetOnSessionStartOnly',
    'appium.options.ios.xcuitest.simulator.scale_factor_option.ScaleFactorOption': 'appium:scaleFactor',
    'appium.options.ios.xcuitest.simulator.shutdown_other_simulators_option.ShutdownOtherSimulatorsOption': 'appium:shutdownOtherSimulators',
    'appium.options.ios.xcuitest.simulator.simulator_devices_set_path_option.SimulatorDevicesSetPathOption': 'appium:simulatorDevicesSetPath',
    'appium.options.ios.xcuitest.simulator.simulator_pasteboard_automatic_sync_option.SimulatorPasteboardAutomaticSyncOption': 'appium:simulatorPasteboardAutomaticSync',
    'appium.options.ios.xcuitest.simulator.simulator_startup_timeout_option.SimulatorStartupTimeoutOption': 'appium:simulatorStartupTimeout',
    'appium.options.ios.xcuitest.simulator.simulator_trace_pointer_option.SimulatorTracePointerOption': 'appium:simulatorTracePointer',
    'appium.options.ios.xcuitest.simulator.simulator_window_center_option.SimulatorWindowCenterOption': 'appium:simulatorWindowCenter',
    'appium.options.ios.xcuitest.wda.allow_provisioning_device_regitration_option.AllowProvisioningDeviceRegistrationOption': 'appium:allowProvisioningDeviceRegistration',
    'appium.options.ios.xcuitest.wda.auto_accept_alerts_option.AutoAcceptAlertsOption': 'appium:autoAcceptAlerts',
    'appium.options.ios.xcuitest.wda.auto_disimiss_alerts_option.AutoDismissAlertsOption': 'appium:autoDismissAlerts',
    'appium.options.ios.xcuitest.wda.derived_data_path_option.DerivedDataPathOption': 'appium:derivedDataPath',
    'appium.options.ios.xcuitest.wda.disable_automatic_screenshots_option.DisableAutomaticScreenshotsOption': 'appium:disableAutomaticScreenshots',
    'appium.options.ios.xcuitest.wda.force_app_launch_option.ForceAppLaunchOption': 'appium:forceAppLaunch',
    'appium.options.ios.xcuitest.wda.keychain_password_option.KeychainPasswordOption': 'appium:keychainPassword',
    'appium.options.ios.xcuitest.wda.keychain_path_option.KeychainPathOption': 'appium:keychainPath',
    'appium.options.ios.xcuitest.wda.max_typing_frequency_option.MaxTypingFrequencyOption': 'appium:maxTypingFrequency',
    'appium.options.ios.xcuitest.wda.mjpeg_server_port_option.MjpegServerPortOption': 'appium:mjpegServerPort',
    'appium.options.ios.xcuitest.wda.prebuilt_wda_path_option.PrebuiltWdaPathOption': 'appium:prebuiltWDAPath',
    'appium.options.ios.xcuitest.wda.process_arguments_option.ProcessArgumentsOption': 'appium:processArguments',
    'appium.options.ios.xcuitest.wda.result_bundle_path_option.ResultBundlePathOption': 'appium:resultBundlePath',
    'appium.options.ios.xcuitest.wda.screenshot_quality_option.ScreenshotQualityOption': 'appium:screenshotQuality',
    'appium.options.ios.xcuitest.wda.should_terminate_app_option.ShouldTerminateAppOption': 'appium:shouldTerminateApp',
    'appium.options.ios.xcuitest.wda.should_use_singleton_test_manager_option.ShouldUseSingletonTestManagerOption': 'appium:shouldUseSingletonTestManager',
    'appium.options.ios.xcuitest.wda.show_xcode_log_option.ShowXcodeLogOption': 'appium:showXcodeLog',
    'appium.options.ios.xcuitest.wda.simple_is_visible_check_option.SimpleIsVisibleCheckOption': 'appium:simpleIsVisibleCheck',
    'appium.options.ios.xcuitest.wda.updated_wda_bundle_id_option.UpdatedWdaBundleIdOption': 'appium:updatedWDABundleId',
    'appium.options.ios.xcuitest.wda.use_native_caching_strategy_option.UseNativeCachingStrategyOption': 'appium:useNativeCachingStrategy',
    'appium.options.ios.xcuitest.wda.use_new_wda_option.UseNewWdaOption': 'appium:useNewWDA',
    'appium.options.ios.xcuitest.wda.use_prebuilt_wda_option.UsePrebuiltWdaOption': 'appium:usePrebuiltWDA',
    'appium.options.ios.xcuitest.wda.use_preinstalled_wda_option.UsePreinstalledWdaOption': 'appium:usePreinstalledWDA',
    'appium.options.ios.xcuitest.wda.use_simple_build_test_option.UseSimpleBuildTestOption': 'appium:useSimpleBuildTest',
    'appium.options.ios.xcuitest.wda.use_xctestrun_file_option.UseXctestrunFileOption': 'appium:useXctestrunFile',
    'appium.options.ios.xcuitest.wda.wait_for_idle_timeout_option.WaitForIdleTimeoutOption': 'appium:waitForIdleTimeout',
    'appium.options.ios.xcuitest.wda.wait_for_quiescence_option.WaitForQuiescenceOption': 'appium:waitForQuiescence',
    'appium.options.ios.xcuitest.wda.wda_base_url_option.WdaBaseUrlOption': 'appium:wdaBaseUrl',
    'appium.options.ios.xcuitest.wda.wda_connection_timeout_option.WdaConnectionTimeoutOption': 'appium:wdaConnectionTimeout',
    'appium.options.ios.xcuitest.wda.wda_eventloop_idle_delay_option.WdaEventloopIdleDelayOption': 'appium:wdaEventloopIdleDelay',
    'appium.options.ios.xcuitest.wda.wda_launch_timeout_option.WdaLaunchTimeoutOption': 'appium:wdaLaunchTimeout',
    'appium.options.ios.xcuitest.wda.wda_local_port_option.WdaLocalPortOption': 'appium:wdaLocalPort',
    'appium.options.ios.xcuitest.wda.wda_startup_retries_option.WdaStartupRetriesOption': 'appium:wdaStartupRetries',
    'appium.options.ios.xcuitest.wda.wda_startup_retry_interval_option.WdaStartupRetryIntervalOption': 'appium:wdaStartupRetryInterval',
    'appium.options.ios.xcuitest.wda.web_driver_agent_url_option.WebDriverAgentUrlOption': 'appium:webDriverAgentUrl',
    'appium.options.ios.xcuitest.wda.xcode_org_id_option.XcodeOrgIdOption': 'appium:xcodeOrgId',
    'appium.options.ios.xcuitest.wda.xcode_signing_id_option.XcodeSigningIdOption': 'appium:xcodeSigningId',
    'appium.options.ios.xcuitest.webview.absolute_web_locations_option.AbsoluteWebLocationsOption': 'appium:absoluteWebLocations',
    'appium.options.ios.xcuitest.webview.additional_webview_bundle_ids_option.AdditionalWebviewBundleIdsOption': 'appium:additionalWebviewBundleIds',
    'appium.options.ios.xcuitest.webview.enable_async_execute_from_https_option.EnableAsyncExecuteFromHttpsOption': 'appium:enableAsyncExecuteFromHttps',
    'appium.options.ios.xcuitest.webview.full_context_list_option.FullContextListOption': 'appium:fullContextList',
    'appium.options.ios.xcuitest.webview.include_safari_in_webviews_option.IncludeSafariInWebviewsOption': 'appium:includeSafariInWebviews',
    'appium.options.ios.xcuitest.webview.native_web_tap_option.NativeWebTapOption': 'appium:nativeWebTap',
    'appium.options.ios.xcuitest.webview.safari_garbage_collect_option.SafariGarbageCollectOption': 'appium:safariGarbageCollect',
    'appium.options.ios.xcuitest.webview.safari_ignore_fraud_warning_option.SafariIgnoreFraudWarningOption': 'appium:safariIgnoreFraudWarning',
    'appium.options.ios.xcuitest.webview.safari_ignore_web_hostnames_option.SafariIgnoreWebHostnamesOption': 'appium:safariIgnoreWebHostnames',
    'appium.options.ios.xcuitest.webview.safari_initial_url_option.SafariInitialUrlOption': 'appium:safariInitialUrl',
    'appium.options.ios.xcuitest.webview.safari_log_all_communication_hex_dump_option.SafariLogAllCommunicationHexDumpOption': 'appium:safariLogAllCommunicationHexDump',
    'appium.options.ios.xcuitest.webview.safari_log_all_communication_option.SafariLogAllCommunicationOption': 'appium:safariLogAllCommunication',
    'appium.options.ios.xcuitest.webview.safari_open_links_in_background_option.SafariOpenLinksInBackgroundOption': 'appium:safariOpenLinksInBackground',
    'appium.options.ios.xcuitest.webview.safari_socket_chunk_size_option.SafariSocketChunkSizeOption': 'appium:safariSocketChunkSize',
    'appium.options.ios.xcuitest.webview.safari_web_inspector_max_frame_length_option.SafariWebInspectorMaxFrameLengthOption': 'appium:safariWebInspectorMaxFrameLength',
    'appium.options.ios.xcuitest.webview.webkit_response_timeout_option.WebkitResponseTimeoutOption': 'appium:webkitResponseTimeout',
    'appium.options.ios.xcuitest.webview.webview_connect_retries_option.WebviewConnectRetriesOption': 'appium:webviewConnectRetries',
    'appium.options.ios.xcuitest.webview.webview_connect_timeout_option.WebviewConnectTimeoutOption': 'appium:webviewConnectTimeout',
    'appium.options.mac.mac2.app_path_option.AppPathOption': 'appium:appPath',
    'appium.options.mac.mac2.arguments_option.ArgumentsOption': 'appium:arguments',
    'appium.options.mac.mac2.bootstrap_root_option.BootstrapRootOption': 'appium:bootstrapRoot',
    'appium.options.mac.mac2.environment_option.EnvironmentOption': 'appium:environment',
    'appium.options.mac.mac2.server_startup_timeout_option.ServerStartupTimeoutOption': 'appium:serverStartupTimeout',
    'appium.options.mac.mac2.show_server_logs_option.ShowServerLogsOption': 'appium:showServerLogs',
    'appium.options.mac.mac2.skip_app_kill_option.SkipAppKillOption': 'appium:skipAppKill',
    'appium.options.mac.mac2.web_driver_agent_mac_url_option.WebDriverAgentMacUrlOption': 'appium:webDriverAgentMacUrl',
    'appium.options.windows.wincore.chromedriver_cdn_url_option.ChromedriverCdnUrlOption': 'appium:chromedriverCdnUrl',
    'appium.options.windows.wincore.chromedriver_executable_path_option.ChromedriverExecutablePathOption': 'appium:chromedriverExecutablePath',
    'appium.options.windows.wincore.delay_after_click_option.DelayAfterClickOption': 'appium:delayAfterClick',
    'appium.options.windows.wincore.delay_before_click_option.DelayBeforeClickOption': 'appium:delayBeforeClick',
    'appium.options.windows.wincore.edgedriver_cdn_url_option.EdgedriverCdnUrlOption': 'appium:edgedriverCdnUrl',
    'appium.options.windows.wincore.edgedriver_executable_path_option.EdgedriverExecutablePathOption': 'appium:edgedriverExecutablePath',
    'appium.options.windows.wincore.ffmpeg_executable_path_option.FfmpegExecutablePathOption': 'appium:ffmpegExecutablePath',
    'appium.options.windows.wincore.force_quit_option.ForceQuitOption': 'ms:forcequit',
    'appium.options.windows.wincore.isolated_script_execution_option.IsolatedScriptExecutionOption': 'appium:isolatedScriptExecution',
    'appium.options.windows.wincore.log_file_option.LogFileOption': 'appium:logFile',
    'appium.options.windows.wincore.perf_metrics_option.PerfMetricsOption': 'appium:perfMetrics',
    'appium.options.windows.wincore.should_close_app_option.ShouldCloseAppOption': 'appium:shouldCloseApp',
    'appium.options.windows.wincore.smooth_pointer_move_option.SmoothPointerMoveOption': 'appium:smoothPointerMove',
    'appium.options.windows.wincore.wait_for_app_launch_option.WaitForAppLaunchOption': 'ms:waitForAppLaunch',
    'appium.options.windows.wincore.webview_devtools_port_option.WebviewDevtoolsPortOption': 'appium:webviewDevtoolsPort',
    'appium.options.windows.wincore.webview_enabled_option.WebviewEnabledOption': 'appium:webviewEnabled',
    'appium.options.windows.windows.app_arguments_option.AppArgumentsOption': 'appium:appArguments',
    'appium.options.windows.windows.app_top_level_window_option.AppTopLevelWindowOption': 'appium:appTopLevelWindow',
    'appium.options.windows.windows.app_working_dir_option.AppWorkingDirOption': 'appium:appWorkingDir',
    'appium.options.windows.windows.create_session_timeout_option.CreateSessionTimeoutOption': 'appium:createSessionTimeout',
    'appium.options.windows.windows.expreimental_web_driver_option.ExperimentalWebDriverOption': 'ms:experimental-webdriver',
    'appium.options.windows.windows.wait_for_app_launch_option.WaitForAppLaunchOption': 'ms:waitForAppLaunch',
}

# Overridden property setters defined directly on concrete AppiumOptions subclasses.
CONCRETE_OVERRIDDEN_SETTERS: list[tuple[type[AppiumOptions], str, Any, str]] = [
    (GeckoOptions, 'system_port', 4444, 'appium:systemPort'),
    (Mac2Options, 'prerun', {'script': 'return 1'}, 'appium:prerun'),
    (Mac2Options, 'postrun', {'command': 'echo done'}, 'appium:postrun'),
    (Mac2Options, 'system_port', 10101, 'appium:systemPort'),
    (Mac2Options, 'system_host', '0.0.0.0', 'appium:systemHost'),
    (Mac2Options, 'bundle_id', 'com.apple.TextEdit', 'appium:bundleId'),
    (WincoreOptions, 'app_top_level_window', '0x001A0B2C', 'appium:appTopLevelWindow'),
    (WindowsOptions, 'app', 'Root', 'appium:app'),
    (WindowsOptions, 'prerun', {'script': 'Write-Output 1'}, 'appium:prerun'),
    (WindowsOptions, 'postrun', {'command': 'Write-Output 2'}, 'appium:postrun'),
    (WindowsOptions, 'system_port', 5556, 'appium:systemPort'),
]


def _discover_options_classes() -> tuple[list[type[AppiumOptions]], list[tuple[type, str, str]]]:
    concrete_classes: list[type[AppiumOptions]] = []
    mixin_entries: list[tuple[type, str, str]] = []

    for modinfo in pkgutil.walk_packages(options_pkg.__path__, options_pkg.__name__ + '.'):
        module = importlib.import_module(modinfo.name)
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if obj.__module__ != modinfo.name or name.startswith('_'):
                continue
            if issubclass(obj, AppiumOptions):
                concrete_classes.append(obj)
            elif name.endswith(('Option', 'Options')):
                props = [k for k, v in obj.__dict__.items() if isinstance(v, property)]
                assert len(props) == 1, f'{modinfo.name}.{name} must expose exactly one property, got {props}'
                fqn = f'{modinfo.name}.{name}'
                assert fqn in EXPECTED_OPTION_WIRE_KEYS, f'{fqn} missing from EXPECTED_OPTION_WIRE_KEYS'
                mixin_entries.append((obj, props[0], EXPECTED_OPTION_WIRE_KEYS[fqn]))

    return concrete_classes, mixin_entries


CONCRETE_OPTIONS_CLASSES, OPTION_MIXIN_ENTRIES = _discover_options_classes()


def _expected_w3c_key(cap_name: str) -> str:
    if cap_name in AppiumOptions.W3C_CAPABILITY_NAMES or ':' in cap_name:
        return cap_name
    return f'{APPIUM_PREFIX}{cap_name}'


_SCALAR_SAMPLES: dict[Any, Any] = {
    bool: True,
    str: 'sample-value',
    int: 42,
    float: 2.5,
    timedelta: timedelta(seconds=5),
}


def _sample_dict_value(annotation: Any) -> dict[Any, Any]:
    args = get_args(annotation)
    if len(args) != 2:
        return {'key': 'value'}
    val_type = args[1]
    val_origin = get_origin(val_type)
    if val_origin is dict:
        return {'com.example.app': {'calendar': 'YES'}}
    if val_origin in (Union, types.UnionType):
        return {'key': ['val1', 'val2']}
    if val_type is timedelta:
        return {'default': timedelta(seconds=5)}
    if val_type is str:
        return {'key': 'value'}
    return {'key': 'value', 'count': 1}


def _sample_value_for_annotation(annotation: Any) -> Any:
    origin = get_origin(annotation)
    if origin in (Union, types.UnionType):
        members = [arg for arg in get_args(annotation) if arg is not type(None)]
        # Prefer concrete scalar/timedelta types first so round-trips are exact
        for preferred in (timedelta, bool, int, float, str):
            if preferred in members:
                return _SCALAR_SAMPLES[preferred]
        return _sample_value_for_annotation(members[0])

    if annotation in _SCALAR_SAMPLES:
        return _SCALAR_SAMPLES[annotation]
    if annotation is dict or origin is dict:
        return _sample_dict_value(annotation)
    if annotation is list or origin is list:
        args = get_args(annotation)
        return [8100, 8101] if args and args[0] is int else ['item1', 'item2']

    raise AssertionError(f'Unhandled option type annotation: {annotation!r}')


def test_all_public_options_classes_are_discovered():
    assert len(CONCRETE_OPTIONS_CLASSES) >= 10
    discovered_fqns = {f'{cls.__module__}.{cls.__name__}' for cls, _, _ in OPTION_MIXIN_ENTRIES}
    assert discovered_fqns == set(EXPECTED_OPTION_WIRE_KEYS.keys())

    # Verify every concrete options class inherits only tested option mixins
    discovered_mixins = {cls for cls, _, _ in OPTION_MIXIN_ENTRIES}
    for concrete_cls in CONCRETE_OPTIONS_CLASSES:
        for base in concrete_cls.__mro__:
            if base.__module__.startswith('appium.options.') and base.__name__.endswith('Option'):
                assert base in discovered_mixins, f'{base} missing from discovered mixins'

    # Verify every concrete subclass overridden property setter is explicitly tested
    tested_overrides = {(cls, prop_name) for cls, prop_name, _, _ in CONCRETE_OVERRIDDEN_SETTERS}
    actual_overrides = {
        (concrete_cls, prop_name)
        for concrete_cls in CONCRETE_OPTIONS_CLASSES
        for prop_name, attr in concrete_cls.__dict__.items()
        if isinstance(attr, property) and prop_name != 'default_capabilities' and attr.fset is not None
    }
    assert actual_overrides == tested_overrides


@pytest.mark.parametrize(
    'mixin_cls,prop_name,expected_wire_key',
    OPTION_MIXIN_ENTRIES,
    ids=[f'{cls.__module__}.{cls.__name__}' for cls, _, _ in OPTION_MIXIN_ENTRIES],
)
def test_option_mixin_default_prefix_and_roundtrip(mixin_cls: type, prop_name: str, expected_wire_key: str):
    class _SingleOption(AppiumOptions, mixin_cls):  # type: ignore[misc,valid-type]
        pass

    options = _SingleOption()
    # Unset option defaults to None
    assert getattr(options, prop_name) is None

    prop = getattr(mixin_cls, prop_name)
    assert isinstance(prop, property)
    assert prop.fset is not None

    hints = get_type_hints(prop.fset)
    param_name = list(inspect.signature(prop.fset).parameters.keys())[1]
    sample = _sample_value_for_annotation(hints[param_name])

    setattr(options, prop_name, sample)
    assert getattr(options, prop_name) == sample

    caps = options.to_capabilities()
    assert expected_wire_key in caps, f'Expected {expected_wire_key!r} in {caps!r}'
    unprefixed = expected_wire_key.removeprefix(APPIUM_PREFIX)
    if expected_wire_key.startswith(APPIUM_PREFIX):
        assert unprefixed not in caps

    w3c_always_match = options.to_w3c()['capabilities']['alwaysMatch']
    assert expected_wire_key in w3c_always_match
    assert w3c_always_match[expected_wire_key] == caps[expected_wire_key]

    # Round-trip through load_capabilities into a fresh instance
    reloaded = _SingleOption().load_capabilities(caps)
    assert getattr(reloaded, prop_name) == sample
    assert reloaded.to_capabilities() == caps

    # Setting capability to None clears it back to default None
    options.set_capability(expected_wire_key, None)
    assert getattr(options, prop_name) is None
    assert expected_wire_key not in options.to_capabilities()


@pytest.mark.parametrize(
    'options_cls,prop_name,sample_value,expected_wire_key',
    CONCRETE_OVERRIDDEN_SETTERS,
    ids=[f'{cls.__name__}.{prop}' for cls, prop, _, _ in CONCRETE_OVERRIDDEN_SETTERS],
)
def test_concrete_options_overridden_setters(
    options_cls: type[AppiumOptions],
    prop_name: str,
    sample_value: Any,
    expected_wire_key: str,
):
    options = options_cls()
    assert getattr(options, prop_name) is None

    setattr(options, prop_name, sample_value)
    assert getattr(options, prop_name) == sample_value
    assert options.to_w3c()['capabilities']['alwaysMatch'][expected_wire_key] == sample_value

    reloaded = options_cls().load_capabilities(options.to_capabilities())
    assert getattr(reloaded, prop_name) == sample_value


@pytest.mark.parametrize(
    'options_cls',
    CONCRETE_OPTIONS_CLASSES,
    ids=[f'{cls.__module__}.{cls.__name__}' for cls in CONCRETE_OPTIONS_CLASSES],
)
def test_concrete_options_defaults_w3c_prefix_and_roundtrip(options_cls: type[AppiumOptions]):
    options = options_cls()
    defaults = options.default_capabilities
    caps = options.to_capabilities()
    assert caps == defaults

    # to_capabilities() must return a shallow copy rather than internal state
    caps['appium:mutatedKey'] = 'mutated'
    assert 'appium:mutatedKey' not in options.to_capabilities()

    always_match = options.to_w3c()['capabilities']['alwaysMatch']
    for key, value in defaults.items():
        expected_key = _expected_w3c_key(key)
        assert always_match[expected_key] == value

    # All unset option properties on the concrete class default to None
    default_keys = set(defaults.keys()) | {_expected_w3c_key(k) for k in defaults}
    for base in options_cls.__mro__:
        if base.__module__.startswith('appium.options.') and base.__name__.endswith('Option'):
            prop_name = next(k for k, v in base.__dict__.items() if isinstance(v, property))
            wire_key = EXPECTED_OPTION_WIRE_KEYS[f'{base.__module__}.{base.__name__}']
            if wire_key not in default_keys and wire_key.removeprefix(APPIUM_PREFIX) not in default_keys:
                assert getattr(options, prop_name) is None

    # Round-trip via load_capabilities
    reloaded = options_cls().load_capabilities(options.to_w3c()['capabilities']['alwaysMatch'])
    assert reloaded.to_w3c() == options.to_w3c()


def test_special_option_conversions_and_vendor_prefixes():
    # JSON-serialized dict and raw string fallback (EspressoBuildConfigOption)
    espresso = EspressoOptions()
    espresso.espresso_build_config = {'toolsVersions': {'gradle': '8.0'}}
    assert espresso.to_capabilities()['appium:espressoBuildConfig'] == '{"toolsVersions": {"gradle": "8.0"}}'
    assert espresso.espresso_build_config == {'toolsVersions': {'gradle': '8.0'}}
    espresso.espresso_build_config = '/path/to/config.json'
    assert espresso.espresso_build_config == '/path/to/config.json'

    # CommandTimeoutsOption supports dict[str, timedelta], timedelta, and int
    xcui = XCUITestOptions()
    xcui.command_timeouts = {'default': timedelta(seconds=2), 'findElement': timedelta(milliseconds=1500)}
    assert xcui.to_capabilities()['appium:commandTimeouts'] == {'default': 2000, 'findElement': 1500}
    assert xcui.command_timeouts == {'default': timedelta(seconds=2), 'findElement': timedelta(milliseconds=1500)}
    xcui.command_timeouts = timedelta(seconds=3)
    assert xcui.to_capabilities()['appium:commandTimeouts'] == '3000'
    assert xcui.command_timeouts == timedelta(seconds=3)
    xcui.command_timeouts = 2500
    assert xcui.command_timeouts == timedelta(milliseconds=2500)

    # PermissionsOption serializes nested dict as JSON
    xcui.permissions = {'com.apple.mobilecal': {'calendar': 'YES'}}
    assert xcui.to_capabilities()['appium:permissions'] == '{"com.apple.mobilecal": {"calendar": "YES"}}'
    assert xcui.permissions == {'com.apple.mobilecal': {'calendar': 'YES'}}

    # Float-second timedelta option
    xcui.wait_for_idle_timeout = 1.5
    assert xcui.wait_for_idle_timeout == timedelta(seconds=1.5)
    xcui.wait_for_idle_timeout = timedelta(milliseconds=500)
    assert xcui.to_capabilities()['appium:waitForIdleTimeout'] == 0.5

    # PathLike conversion on Mac2Options
    mac = Mac2Options()
    mac.app_path = Path('/Applications/Calculator.app')
    assert mac.app_path == str(Path('/Applications/Calculator.app'))

    # Vendor-prefixed capabilities must not receive an extra appium: prefix
    gecko = GeckoOptions()
    gecko.firefox_options = {'args': ['-headless']}
    assert 'moz:firefoxOptions' in gecko.to_w3c()['capabilities']['alwaysMatch']
    assert 'appium:moz:firefoxOptions' not in gecko.to_w3c()['capabilities']['alwaysMatch']

    safari = SafariOptions()
    safari.use_simulator = True
    assert safari.to_w3c()['capabilities']['alwaysMatch']['safari:useSimulator'] is True
    assert 'appium:safari:useSimulator' not in safari.to_w3c()['capabilities']['alwaysMatch']

    win = WindowsOptions()
    win.wait_for_app_launch = timedelta(seconds=12)
    assert win.to_w3c()['capabilities']['alwaysMatch']['ms:waitForAppLaunch'] == 12
    assert win.wait_for_app_launch == timedelta(seconds=12)

    wincore = WincoreOptions()
    wincore.browser_name = 'edge'
    assert wincore.to_w3c()['capabilities']['alwaysMatch']['browserName'] == 'edge'
    assert 'appium:browserName' not in wincore.to_w3c()['capabilities']['alwaysMatch']
