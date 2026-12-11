import pytest

from script.docs_check import HARDCODED_VERSION, MANGLED, check, compatibility_problems, long_python_blocks

LONG = '```python\n' + '\n'.join(f'line_{i} = {i}' for i in range(5)) + '\n```\n'


def test_a_long_inline_python_block_is_found():
    assert long_python_blocks('text\n\n' + LONG) == [(3, 5)]


def test_short_blocks_other_languages_and_included_snippets_are_fine():
    short = '```python\nx = 1\n```\n'
    shell = '```bash\n' + 'echo 1\n' * 6 + '```\n'
    included = '```python\n--8<-- "file.py:section"\n```\n'

    assert long_python_blocks(short + shell + included) == []


def test_an_indented_block_in_a_list_is_found():
    assert long_python_blocks('- item\n\n    ' + LONG.replace('\n', '\n    ').rstrip(' ')) == [(3, 5)]


def test_the_docs_have_no_new_inline_blocks():
    assert check() == []


def test_a_snippet_include_rewritten_by_a_formatter_is_found():
    assert MANGLED.search("--8 < --'file.py:section'")
    assert not MANGLED.search('--8<-- "file.py:section"')


@pytest.mark.parametrize(
    'text', ['`appium-python-client>=7.0.0b0,<8`', 'the release `7.0.0b1`', 'tag `v7.0.0-beta.2`', '`>=1.0,<2`']
)
def test_a_hardcoded_current_version_is_found(text):
    assert HARDCODED_VERSION.search(text)


@pytest.mark.parametrize('text', ['tag `v<X.Y.Z>-beta.N`', '`X.Y.ZbN`', 'driver 13.0.0 removed it', 'Selenium 4.51 or newer'])
def test_placeholders_and_other_numbers_are_fine(text):
    assert not HARDCODED_VERSION.search(text)


def test_the_compatibility_table_matches_pyproject():
    assert compatibility_problems() == []
