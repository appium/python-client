import httpretty
import pytest

from appium_testkit.android_contract import cases_for, run_case
from drivers.uiautomator2.tests.helper import android_w3c_driver


@pytest.mark.parametrize('case', cases_for('uiautomator2'), ids=lambda c: c.id)
@httpretty.activate
def test_mobile_command_on_the_wire(case):
    run_case(android_w3c_driver(), case)
