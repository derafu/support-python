"""Tests for ``is_empty``, ``is_set``, ``dictionary_merge`` and files."""

import inspect
from pathlib import Path

import pytest

from derafu_support import is_empty as is_empty_module
from derafu_support import is_set as is_set_module
from derafu_support.dictionary_file_operations import (
    dict_load_from_csv,
    dict_save_to_csv,
    dict_save_to_json,
)
from derafu_support.dictionary_merge import merge
from derafu_support.is_empty import (
    NotIndexableError,
    UnsupportedTypeError,
    is_empty,
)
from derafu_support.is_set import (
    KeysRequiredError,
    NotADictionaryError,
    is_set,
)

EMPTY_VALUES: list[object] = [
    None,
    '',
    '0',
    '0.0',
    0,
    0.0,
    False,
    {},
    [],
    (),
    set(),
]
NON_EMPTY_VALUES: list[object] = [
    '1',
    'text',
    1,
    1.1,
    True,
    {'a': 1},
    [1],
    (1,),
    {1},
]


@pytest.mark.parametrize('value', EMPTY_VALUES)
def test_empty_values(value: object) -> None:
    """Empty values according to their type."""
    assert is_empty(value) is True


@pytest.mark.parametrize('value', NON_EMPTY_VALUES)
def test_non_empty_values(value: object) -> None:
    """Non-empty values according to their type."""
    assert is_empty(value) is False


@pytest.mark.parametrize(
    ('data', 'key', 'empty'),
    [
        ({'a': {'b': 0}}, 'a.b', True),
        ({'a': {'b': 1}}, 'a.b', False),
        ({'a': {'b': {'c': None}}}, 'a.b.c', True),
        ({'a': {'b': {'c': 'value'}}}, 'a.b.c', False),
        ({'a': {'b': 1}}, 'a.c', True),
        ({'a': {}}, 'a.b', True),
        ({'a': 'xyz'}, 'a.b', True),
    ],
)
def test_empty_values_with_key(
    data: dict[str, object], key: str, *, empty: bool
) -> None:
    """Key paths in nested dictionaries."""
    assert is_empty(data, key) is empty


def test_is_empty_errors() -> None:
    """Unsupported types and paths that cannot be walked."""
    with pytest.raises(UnsupportedTypeError):
        is_empty(object())
    with pytest.raises(AttributeError):
        is_empty(b'')
    with pytest.raises(NotIndexableError):
        is_empty({'a': None}, 'a.b')
    with pytest.raises(TypeError):
        is_empty({'a': 'b'}, 'a.b')


def test_not_indexable_error_is_shared() -> None:
    """``is_empty`` and ``is_set`` raise the same ``NotIndexableError``."""
    assert is_empty_module.NotIndexableError is is_set_module.NotIndexableError
    with pytest.raises(NotIndexableError):
        is_empty({'a': None}, 'a.b')
    with pytest.raises(NotIndexableError):
        is_set({'a': 'text'}, 'a.b')


def test_is_set() -> None:
    """Defined, missing and None paths."""
    data: dict[str, object] = {'a': {'b': 1, 'c': None}}
    assert is_set(data, 'a.b') is True
    assert is_set(data, 'a.c') is False
    assert is_set(data, 'a.x') is False
    with pytest.raises(NotADictionaryError):
        is_set([], 'a')
    with pytest.raises(KeysRequiredError):
        is_set(data)
    with pytest.raises(TypeError):
        is_set({'a': 'text'}, 'a.b')


def test_merge() -> None:
    """Merges recursively and the second dictionary wins."""
    a: dict[str, object] = {
        'other': 1,
        'more': {},
        'kind': {'house1': 1, 'house': ['1', '2']},
    }
    b: dict[str, object] = {'kind': {'house': ['3', '4']}, 'new': True}
    result = merge(a, b)
    assert result is a
    assert a == {
        'other': 1,
        'more': {},
        'kind': {'house1': 1, 'house': ['3', '4']},
        'new': True,
    }


def test_json_options_are_keyword_only() -> None:
    """``sort_keys`` and ``indent`` can only be passed by name."""
    parameters = inspect.signature(dict_save_to_json).parameters
    for name in ('sort_keys', 'indent'):
        assert parameters[name].kind is inspect.Parameter.KEYWORD_ONLY


def test_json(tmp_path: Path) -> None:
    """Saves data as indented JSON."""
    path = tmp_path / 'data.json'
    dict_save_to_json(path, {'b': 1, 'a': [1, 2]}, sort_keys=True, indent=1)
    assert path.read_text(encoding='utf-8') == (
        '{\n "a": [\n  1,\n  2\n ],\n "b": 1\n}'
    )


def test_csv(tmp_path: Path) -> None:
    """Saves and reads CSV; without rows the file is left empty."""
    path = tmp_path / 'data.csv'
    rows = [{'a': 'ñ', 'b': 1}, {'a': 'x', 'b': 2}]
    dict_save_to_csv(path, rows)
    assert dict_load_from_csv(path) == [
        {'a': 'ñ', 'b': '1'},
        {'a': 'x', 'b': '2'},
    ]
    dict_save_to_csv(path, [])
    assert not path.read_text(encoding='utf-8')
