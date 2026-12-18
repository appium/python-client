import pytest

from script.release_dists import environment_of, plan, project_of


def test_a_module_is_uploaded_from_the_environment_named_after_its_unit():
    result = plan(
        [
            'appium_python_client_mac2_driver-1.0.0b1-py3-none-any.whl',
            'appium_python_client_mac2_driver-1.0.0b1.tar.gz',
        ]
    )

    assert result['core'] == ''
    assert result['modules'] == {
        'include': [
            {
                'environment': 'mac2-driver',
                'files': 'appium_python_client_mac2_driver-1.0.0b1-py3-none-any.whl '
                'appium_python_client_mac2_driver-1.0.0b1.tar.gz',
            }
        ]
    }


def test_the_core_has_no_environment_and_is_not_a_module():
    result = plan(['appium_python_client-7.0.0b1-py3-none-any.whl', 'appium_python_client-7.0.0b1.tar.gz'])

    assert result == {
        'core': 'appium_python_client-7.0.0b1-py3-none-any.whl appium_python_client-7.0.0b1.tar.gz',
        'modules': {'include': []},
    }


def test_the_core_and_each_module_are_separate_uploads():
    result = plan(
        [
            'appium_python_client-7.0.0b1-py3-none-any.whl',
            'appium_python_client_storage_plugin-1.0.0b1-py3-none-any.whl',
            'appium_python_client_flutter_integration_driver-1.0.0b1.tar.gz',
        ]
    )

    assert result['core'] == 'appium_python_client-7.0.0b1-py3-none-any.whl'
    assert [m['environment'] for m in result['modules']['include']] == ['flutter-integration-driver', 'storage-plugin']


@pytest.mark.parametrize(
    'filename',
    ['appium_python_client_images_plugin-1.0.0b1.tar.gz', 'appium-python-client-images-plugin-1.0.0b1.tar.gz'],
)
def test_wheel_and_sdist_names_resolve_to_the_same_project(filename):
    assert project_of(filename) == 'appium_python_client_images_plugin'
    assert environment_of(project_of(filename)) == 'images-plugin'


def test_nothing_built_uploads_nothing():
    assert plan([]) == {'core': '', 'modules': {'include': []}}
