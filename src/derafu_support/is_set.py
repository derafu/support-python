"""Check for keys (or key paths) defined in a dictionary."""

from collections.abc import Mapping
from typing import TypeIs

from derafu_support.exceptions import NotIndexableError

__all__ = [
    'IsSetArgumentError',
    'KeysRequiredError',
    'NotADictionaryError',
    'NotIndexableError',
    'is_set',
]


class IsSetArgumentError(AttributeError):

    """
    Invalid argument for ``is_set()``.

    It inherits from ``AttributeError``, the exception previously raised in
    these cases, so as not to break code that already catches it.
    """


class NotADictionaryError(IsSetArgumentError):

    """The value given to ``is_set()`` is not a dictionary."""

    def __init__(self) -> None:
        """Create the error with its message."""
        super().__init__('A dictionary was expected')


class KeysRequiredError(IsSetArgumentError):

    """No keys were given to ``is_set()``."""

    def __init__(self) -> None:
        """Create the error with its message."""
        super().__init__('The dictionary keys must be given')


def _is_dict(value: object) -> TypeIs[dict[object, object]]:
    """
    Tell whether a value is a ``dict``.

    :param value: Value to check.
    :return: True if it is a ``dict``.
    :rtype: bool
    """
    return isinstance(value, dict)


def _is_mapping(value: object) -> TypeIs[Mapping[object, object]]:
    """
    Tell whether a value is a dictionary (or a mapping).

    :param value: Value to check.
    :return: True if it is a ``Mapping``.
    :rtype: bool
    """
    return isinstance(value, Mapping)


def is_set(var: object, keys: str | None = None) -> bool:
    """
    Tell whether a key (or ``a.b.c`` path) exists and is not ``None``.

    :param var: Dictionary to search.
    :param keys: Key, or path of keys separated by dots.
    :return: True if the whole path exists and its value is not ``None``.
    :rtype: bool
    :raises NotADictionaryError: If ``var`` is not a dictionary.
    :raises KeysRequiredError: If no keys are given.
    :raises NotIndexableError: If an intermediate value of the path is not a
        dictionary (for example, a string or a number).
    """
    if not _is_dict(var):
        raise NotADictionaryError
    if keys is None:
        raise KeysRequiredError
    var_search: object = var
    for key in keys.split('.'):
        if not _is_mapping(var_search):
            raise NotIndexableError(type(var_search))
        try:
            var_search = var_search[key]
        except KeyError:
            return False
        if var_search is None:
            return False
    return True
