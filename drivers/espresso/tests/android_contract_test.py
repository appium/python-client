import httpretty
import pytest

from appium_testkit.android_contract import cases_for, run_case
from drivers.espresso.tests.helper import espresso_w3c_driver


@pytest.mark.parametrize('case', cases_for('espresso'), ids=lambda c: c.id)
@httpretty.activate
def test_mobile_command_on_the_wire(case):
    run_case(espresso_w3c_driver(), case)
