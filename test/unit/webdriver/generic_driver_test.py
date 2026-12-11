import pytest

from appium.webdriver.webdriver import WebDriver

# Commands served by some drivers only: the generic driver must not carry them
DRIVER_ONLY = [
    'current_activity',
    'current_package',
    'open_notifications',
    'press_keycode',
    'long_press_keycode',
    'keyevent',
    'lock',
    'unlock',
    'is_locked',
    'shake',
    'touch_id',
    'toggle_touch_id_enrollment',
    'finger_print',
    'hide_keyboard',
    'is_keyboard_shown',
    'background_app',
    'activate_app',
    'terminate_app',
    'install_app',
    'remove_app',
    'is_app_installed',
    'query_app_state',
    'app_strings',
    'get_clipboard',
    'set_clipboard',
    'get_clipboard_text',
    'set_clipboard_text',
    'device_time',
    'get_device_time',
    'pull_file',
    'pull_folder',
    'push_file',
    'start_recording_screen',
    'stop_recording_screen',
    'set_location',
    'location',
    'toggle_location_services',
    'get_display_density',
    'network_connection',
    'toggle_wifi',
    'set_network_speed',
    'make_gsm_call',
    'set_gsm_signal',
    'set_gsm_voice',
    'send_sms',
    'set_power_capacity',
    'set_power_ac',
    'get_performance_data',
    'get_performance_data_types',
    'get_system_bars',
    'press_button',
    'battery_info',
]

# What every Appium server session supports
GENERIC = [
    'get_status',
    'get_settings',
    'update_settings',
    'contexts',
    'current_context',
    'log_event',
    'get_log',
    'orientation',
    'add_commands',
]


@pytest.mark.parametrize('name', DRIVER_ONLY)
def test_generic_driver_has_no_driver_only_command(name):
    assert not hasattr(WebDriver, name)


@pytest.mark.parametrize('name', GENERIC)
def test_generic_driver_keeps_the_base_commands(name):
    assert hasattr(WebDriver, name)
