from script.docs_api import NAV_MARKER, PATHS_MARKER, ROOT, TEMPLATE, core_modules, module_dirs, module_modules, nav, slug


def test_the_core_modules_are_the_public_ones_of_the_page():
    names = core_modules()

    assert 'appium.webdriver.webdriver' in names
    assert 'appium.webdriver.appium_service' in names
    assert not any('_internal' in name or name.endswith('locator_converter') for name in names)


def test_a_module_lists_its_package_and_public_submodules_only():
    names = module_modules(ROOT / 'drivers' / 'mac2')

    assert 'appium.drivers.mac2' in names
    assert 'appium.drivers.mac2.driver' in names
    assert not any(part.startswith('_') for name in names for part in name.split('.'))


def test_every_module_has_a_source_root():
    assert all((module / 'src' / 'appium').is_dir() for module in module_dirs())


def test_the_template_has_the_markers_the_generator_fills():
    template = TEMPLATE.read_text()

    assert PATHS_MARKER in template
    assert NAV_MARKER in template


def test_the_nav_has_one_page_per_group():
    groups = {'Core': ['appium.version'], 'Drivers / mac2': ['appium.drivers.mac2']}

    assert slug('Drivers / mac2') == 'drivers-mac2'
    assert nav(groups).splitlines()[-2:] == ['      - "Core": api/core.md', '      - "Drivers / mac2": api/drivers-mac2.md']
