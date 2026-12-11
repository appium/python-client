"""The migration guide and the codemod describe the same migration: everything the codemod rewrites or reports is in the guide."""

from pathlib import Path

import pytest

from tools.migrate_v6_to_v7 import rules

GUIDE = (Path(__file__).resolve().parents[3] / 'docs' / 'migration' / 'v6-to-v7.md').read_text(encoding='utf-8')


def test_every_options_and_driver_class_is_in_the_guide():
    for module, driver_class in rules.OPTIONS.values():
        assert module in GUIDE
        assert driver_class in GUIDE
    for options_class in rules.OPTIONS:
        assert options_class in GUIDE


@pytest.mark.parametrize('constant', sorted(rules.LOCATORS))
def test_every_moved_locator_is_in_the_guide(constant):
    class_name = rules.LOCATORS[constant][1]

    assert class_name in GUIDE
    parts = constant.split('_')
    wildcards = ['_'.join(parts[:i]) + '_*' for i in range(1, len(parts))]
    assert constant in GUIDE or any(wildcard in GUIDE for wildcard in wildcards)


@pytest.mark.parametrize('new', sorted({new for new, _ in rules.NAME_MOVES.values() if new} | set(rules.MODULE_MOVES.values())))
def test_every_new_module_is_in_the_guide(new):
    assert new in GUIDE or new.rsplit('.', 1)[0] in GUIDE


def test_every_renamed_name_is_in_the_guide():
    for new_module, new_name in rules.NAME_MOVES.values():
        if new_name:
            assert new_name in GUIDE


@pytest.mark.parametrize('name', sorted([*rules.REMOVED_ATTRIBUTES, *rules.REMOVED_NAMES, *rules.PLUGIN_METHODS]))
def test_every_removed_or_plugin_name_is_in_the_guide(name):
    assert name in GUIDE
