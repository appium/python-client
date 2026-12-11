from script.docs_check import MANGLED, check, long_python_blocks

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
