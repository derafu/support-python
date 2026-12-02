"""Check for "empty" values using rules per data type."""

from collections.abc import Mapping
from typing import TypeIs

from derafu_support.exceptions import NotIndexableError

__all__ = ['NotIndexableError', 'UnsupportedTypeError', 'is_empty']


class UnsupportedTypeError(AttributeError):

    """
    Data type that ``is_empty()`` cannot check.

    It inherits from ``AttributeError``, the exception previously raised in
    this case, so as not to break code that already catches it.
    """

    def __init__(self, value_type: type) -> None:
        """
        Create the error with the unsupported type.

        :param value_type: Type of the value received.
        """
        super().__init__(
            'Unsupported data type for is_empty(): ' + str(value_type)
        )


def _is_mapping(value: object) -> TypeIs[Mapping[object, object]]:
    """
    Tell whether a value is a dictionary.

    :param value: Value to check.
    :return: True if it is a ``dict``.
    :rtype: bool
    """
    return isinstance(value, dict)


def _is_collection(
    value: object,
) -> TypeIs[list[object] | tuple[object, ...] | set[object]]:
    """
    Tell whether a value is a list, a tuple or a set.

    :param value: Value to check.
    :return: True if it is a ``list``, ``tuple`` or ``set``.
    :rtype: bool
    """
    return isinstance(value, list | tuple | set)


def _is_empty_dict(var: Mapping[object, object], key: str | None) -> bool:
    """
    Tell whether a dictionary, or the value of one of its keys, is empty.

    :param var: Dictionary to check.
    :param key: Key (or ``a.b.c`` path) to check; if None, it checks that
        the dictionary has keys.
    :return: True if it is empty, or if the key does not exist or its value
        is empty.
    :rtype: bool
    """
    # without a specific key, check that the dictionary has something
    if key is None:
        return len(var) == 0
    # look up the final value of the variable following the given key
    value: object = var
    for k in key.split('.'):
        if not _is_mapping(value):
            # in a list, tuple, set or string without the key, the key does
            # not exist; otherwise the key cannot be looked up
            if (_is_collection(value) or isinstance(value, str)) and (
                k not in value
            ):
                return True
            raise NotIndexableError(type(value))
        if k not in value:
            return True
        value = value[k]
    # the key exists in the dictionary: check whether its value is non-empty
    return is_empty(value)


def is_empty(var: object, key: str | None = None) -> bool:
    """
    Tell whether a variable is "empty", with rules based on its type.

    - ``None``: always empty.
    - Dictionaries: no keys; or, if ``key`` is given, the key does not exist
      or its value is empty. ``key`` can be a path (``a.b.c``).
    - Lists, tuples and sets: length 0.
    - Strings: ``''``, ``'0'`` or ``'0.0'``.
    - Integers and floats: 0. ``False`` counts as 0 (``bool`` is an
      ``int``).

    :param var: Variable to check.
    :param key: Key (or path of keys) to check if ``var`` is a dictionary.
    :return: True if the variable is empty according to the rules above.
    :rtype: bool
    :raises UnsupportedTypeError: If the type of ``var`` is not one of the
        above.
    :raises NotIndexableError: If the ``key`` path goes through a value that
        is not a dictionary and the key cannot be looked up in it.
    """
    # if the variable is None the rest is not checked because it is empty
    if var is None:
        return True
    # dictionaries
    if _is_mapping(var):
        return _is_empty_dict(var, key)
    # lists, tuples and sets
    if _is_collection(var):
        return len(var) == 0
    # strings
    if isinstance(var, str):
        return var in {'0', '0.0', ''}
    # integers (including bool) and floats
    if isinstance(var, int | float):
        return var == 0
    # data type not supported for the emptiness check
    raise UnsupportedTypeError(type(var))
