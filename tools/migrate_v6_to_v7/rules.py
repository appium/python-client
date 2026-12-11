"""The v6 -> v7 rewrite tables. Keep them in sync with architecture/migration-notes.md."""

from __future__ import annotations

# (old module, imported name) -> (new module, new name); the name stays when it is None
NAME_MOVES: dict[tuple[str, str], tuple[str, str | None]] = {
    # terminology
    ('appium.webdriver.mobilecommand', 'MobileCommand'): ('appium.webdriver.appium_command', 'AppiumCommand'),
    ('appium.webdriver.errorhandler', 'MobileErrorHandler'): ('appium.webdriver.errorhandler', 'AppiumErrorHandler'),
    ('appium.webdriver.switch_to', 'MobileSwitchTo'): ('appium.webdriver.switch_to', 'AppiumSwitchTo'),
    # plugins
    ('appium.webdriver.extensions.images_comparison', 'ImagesComparison'): ('appium.plugins.images', 'ImagesMixin'),
    ('appium.webdriver.extensions.execute_driver', 'ExecuteDriver'): (
        'appium.plugins.execute_driver',
        'ExecuteDriverMixin',
    ),
}

# Options classes: name -> (driver module, driver class)
OPTIONS: dict[str, tuple[str, str]] = {
    'UiAutomator2Options': ('appium.drivers.uiautomator2', 'UiAutomator2Driver'),
    'EspressoOptions': ('appium.drivers.espresso', 'EspressoDriver'),
    'XCUITestOptions': ('appium.drivers.xcuitest', 'XCUITestDriver'),
    'SafariOptions': ('appium.drivers.safari', 'SafariDriver'),
    'Mac2Options': ('appium.drivers.mac2', 'Mac2Driver'),
    'WincoreOptions': ('appium.drivers.wincore', 'WincoreDriver'),
    'GeckoOptions': ('appium.drivers.gecko', 'GeckoDriver'),
    'FlutterOptions': ('appium.drivers.flutter_integration', 'FlutterIntegrationDriver'),
}
# every old module path that exported the options class
OPTIONS_OLD_MODULES: dict[str, tuple[str, ...]] = {
    'UiAutomator2Options': (
        'appium.options.android',
        'appium.options.android.uiautomator2',
        'appium.options.android.uiautomator2.base',
    ),
    'EspressoOptions': (
        'appium.options.android',
        'appium.options.android.espresso',
        'appium.options.android.espresso.base',
    ),
    'XCUITestOptions': ('appium.options.ios', 'appium.options.ios.xcuitest', 'appium.options.ios.xcuitest.base'),
    'SafariOptions': ('appium.options.ios', 'appium.options.ios.safari', 'appium.options.ios.safari.base'),
    'Mac2Options': ('appium.options.mac', 'appium.options.mac.mac2', 'appium.options.mac.mac2.base'),
    'WincoreOptions': (
        'appium.options.windows',
        'appium.options.windows.wincore',
        'appium.options.windows.wincore.base',
    ),
    'GeckoOptions': ('appium.options.gecko', 'appium.options.gecko.base'),
    'FlutterOptions': ('appium.options.flutter_integration', 'appium.options.flutter_integration.base'),
}
for _name, _modules in OPTIONS_OLD_MODULES.items():
    for _module in _modules:
        NAME_MOVES[(_module, _name)] = (OPTIONS[_name][0], None)

# Modules that moved as a whole: old module -> new module (names keep their spelling)
MODULE_MOVES: dict[str, str] = {
    'appium.common.helper': 'appium._internal.helper',
    'appium.common.logger': 'appium._internal.logger',
    **{
        f'appium.webdriver.extensions.flutter_integration.{m}': f'appium.drivers.flutter_integration.extensions.{m}'
        for m in ('flutter_commands', 'flutter_finder', 'scroll_directions')
    },
}

# Modules of the shared device layer that every serving driver now carries its own copy of.
# They are rewritten only when the driver is given (--driver).
_ANDROID = ('uiautomator2', 'espresso')
_APPS = (*_ANDROID, 'xcuitest')
_SHARED: dict[str, tuple[str, ...]] = {
    **{
        f'appium.webdriver.extensions.android.{m}': _ANDROID
        for m in (
            'activities',
            'common',
            'display',
            'gsm',
            'nativekey',
            'network',
            'performance',
            'power',
            'sms',
            'system_bars',
        )
    },
    'appium.webdriver.connectiontype': _ANDROID,
    'appium.webdriver.applicationstate': _APPS,
    'appium.webdriver.clipboard_content_type': _APPS,
    **{
        f'appium.webdriver.extensions.{m}': _APPS
        for m in ('applications', 'clipboard', 'device_time', 'hw_actions', 'keyboard', 'location', 'remote_fs')
    },
    'appium.webdriver.extensions.screen_record': (*_APPS, 'mac2', 'safari'),
    'appium.webdriver.extensions.execute_mobile_command': ('uiautomator2', 'xcuitest'),
}
SHARED_MODULES: dict[str, dict[str, str]] = {
    old: {driver: f'appium.drivers.{driver}.extensions.{old.rsplit(".", 1)[1]}' for driver in drivers}
    for old, drivers in _SHARED.items()
}

# AppiumBy.<NAME> -> (module, class); the constant name stays
LOCATORS: dict[str, tuple[str, str]] = {
    **{
        n: ('appium.drivers.uiautomator2', 'UiAutomator2By')
        for n in ('ANDROID_PREDICATE', 'ANDROID_CLASS_CHAIN', 'ANDROID_UIAUTOMATOR')
    },
    **{
        n: ('appium.drivers.espresso', 'EspressoBy')
        for n in ('ANDROID_VIEWTAG', 'ANDROID_DATA_MATCHER', 'ANDROID_VIEW_MATCHER', 'ANDROID_TEXT')
    },
    **{n: ('appium.drivers.xcuitest', 'XCUITestBy') for n in ('IOS_PREDICATE', 'IOS_CLASS_CHAIN')},
    'WINDOWS_UI_AUTOMATION': ('appium.drivers.wincore', 'WincoreBy'),
    'IMAGE': ('appium.plugins.images', 'ImagesBy'),
    **{
        n: ('appium.drivers.flutter_integration', 'FlutterBy')
        for n in (
            'FLUTTER_INTEGRATION_KEY',
            'FLUTTER_INTEGRATION_TEXT',
            'FLUTTER_INTEGRATION_TEXT_CONTAINING',
            'FLUTTER_INTEGRATION_SEMANTICS_LABEL',
            'FLUTTER_INTEGRATION_TYPE',
        )
    },
}
MAC2_LOCATORS = frozenset({'IOS_PREDICATE', 'IOS_CLASS_CHAIN'})  # --driver mac2 sends them to Mac2By

# Methods that were on every driver and are plugin methods now: method -> (plugin module, plugin class)
PLUGIN_METHODS: dict[str, tuple[str, str]] = {
    'match_images_features': ('appium.plugins.images', 'ImagesPlugin'),
    'find_image_occurrence': ('appium.plugins.images', 'ImagesPlugin'),
    'get_images_similarity': ('appium.plugins.images', 'ImagesPlugin'),
    'execute_driver': ('appium.plugins.execute_driver', 'ExecuteDriverPlugin'),
}

# Reported, never rewritten
REMOVED_ATTRIBUTES: dict[str, str] = {
    name: 'XCUITestOptions no longer has this capability (removed from the driver)'
    for name in (
        'launch_with_idb',
        'simple_is_visible_check',
        'include_device_caps_to_session_info',
        'webkit_response_timeout',
        'app_install_strategy',
        'calendar_access_authorized',
        'use_simple_build_test',
        'wait_for_quiescence',
    )
}
REMOVED_NAMES: dict[str, str] = {
    'WindowsOptions': 'the legacy Windows driver options were removed; use WincoreOptions with the WinCore driver',
}
# Deep imports of the option mixins: each driver has its own copies now
DEEP_IMPORT_PREFIXES: tuple[str, ...] = (
    'appium.options.android.common',
    'appium.options.android.uiautomator2.',
    'appium.options.android.espresso.',
    'appium.options.ios.xcuitest.',
    'appium.options.ios.safari.',
    'appium.options.mac.mac2.',
    'appium.options.windows.',
    'appium.options.gecko.',
    'appium.options.flutter_integration.',
)
# appium.options.common keeps only these; every other module there is gone
OPTIONS_COMMON_KEPT = frozenset(
    {
        'base',
        'supports_capabilities',
        'automation_name_option',
        'browser_name_option',
        'event_timings_option',
        'full_reset_option',
        'new_command_timeout_option',
        'no_reset_option',
        'print_page_source_on_find_failure_option',
    }
)
