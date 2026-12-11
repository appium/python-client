import pytest

from script.affected import CONFIG, ROOT, affected, module_dirs


@pytest.fixture
def one_e2e_job(monkeypatch):
    """Only xcuitest has an e2e job, so the tests do not depend on which modules have one."""
    monkeypatch.setitem(CONFIG, 'e2e', {'drivers/xcuitest': ['xcuitest_test']})


def test_a_module_change_runs_that_module_and_the_cross_module_tests_only(one_e2e_job):
    result = affected(['drivers/mac2/src/appium/drivers/mac2/by.py', 'drivers/mac2/tests/mac2_driver_test.py'])

    assert result['scope'] == 'modules'
    assert result['modules'] == ['drivers/mac2']
    assert result['pytest_args'] == 'test/integration drivers/mac2'
    assert result['core'] is False
    assert result['e2e'] == []


def test_two_modules_run_two_modules_and_their_e2e_jobs(one_e2e_job):
    result = affected(['drivers/xcuitest/tests/a.py', 'drivers/gecko/pyproject.toml'])

    assert result['modules'] == ['drivers/gecko', 'drivers/xcuitest']
    assert result['e2e'] == ['xcuitest_test']


@pytest.mark.parametrize(
    'path',
    [
        'src/appium/webdriver/webdriver.py',
        'testkit/src/appium_testkit/mock_server.py',
        'test/unit/webdriver/session_test.py',
        'pyproject.toml',
        'uv.lock',
        'script/check_modules.py',
        '.github/workflows/unit-test.yml',
        'docs/extending/public-modules.md',
    ],
)
def test_a_core_or_shared_change_runs_everything(path):
    result = affected([path])

    assert result['scope'] == 'all'
    assert result['core'] is True
    assert result['pytest_args'] == ''
    assert 'drivers/mac2' in result['modules'] and 'plugins/storage' in result['modules']
    assert result['e2e'] == sorted({job for jobs in CONFIG['e2e'].values() for job in jobs})


@pytest.mark.parametrize(
    'path',
    [
        'README.md',
        'drivers/mac2/README.md',
        'examples/acme_driver/README.md',
        'tools/migrate_v6_to_v7/README.md',
        'docs/index.rst',
        'CHANGELOG.md',
        'docs/contributing/release.md',
        'mkdocs.yml',
        '.github/workflows/docs.yml',
        '.github/workflows/publish.yml',
    ],
)
def test_documentation_and_release_changes_run_nothing(path):
    result = affected([path])

    assert result['scope'] == 'none'
    assert result['unit'] is False
    assert result['e2e'] == []


def test_a_documentation_change_does_not_hide_a_module_change():
    assert affected(['README.md', 'drivers/safari/tests/x.py'])['modules'] == ['drivers/safari']


def test_the_sample_client_only_runs_its_own_tests():
    result = affected(['examples/acme_driver/src/acme_appium/driver.py'])

    assert result['pytest_args'] == 'examples'
    assert result['modules'] == []
    assert result['core'] is False


@pytest.mark.parametrize(
    'path',
    [
        'tools/migrate_v6_to_v7/rules.py',
        'test/unit/tools/migrate_v6_to_v7_test.py',
        'docs/migration/v6-to-v7.md',
    ],
)
def test_the_codemod_and_its_guide_only_run_the_codemod_tests(path):
    result = affected([path])

    assert result['pytest_args'] == 'test/unit/tools'
    assert result['unit'] is True
    assert result['modules'] == []
    assert result['core'] is False
    assert result['e2e'] == []


def test_the_core_functional_test_only_runs_the_appium_service_e2e_job():
    result = affected(['test/service/appium_service_test.py'])

    assert result['unit'] is False
    assert result['e2e'] == ['appium_service_test']


def test_a_forced_full_run_runs_everything():
    assert affected(['README.md'], everything=True)['scope'] == 'all'


def test_the_e2e_scopes_name_real_modules_and_real_workflow_jobs():
    workflow = (ROOT / '.github' / 'workflows' / 'functional-test.yml').read_text()
    for scope, jobs in CONFIG['e2e'].items():
        assert scope in module_dirs() or scope == 'test/service'
        for job in jobs:
            assert f'\n  {job}:\n' in workflow, f'{job} is not a job of functional-test.yml'
