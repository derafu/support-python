"""Tests for ``encoding``, ``gravatar``, ``number_format`` and ``log``."""

import base64
import inspect

import pytest

from derafu_support.encoding import base64_decode
from derafu_support.gravatar import email_md5, gravatar_url
from derafu_support.log import LogMessage, MemoryLogging
from derafu_support.number_format import format_number

# messages logged by _log_one_per_level(), one per level
MESSAGES_PER_LEVEL = 5
# level that is not a standard one
NON_STANDARD_LEVEL = 15


def test_base64_without_padding_and_with_newlines() -> None:
    """It decodes even with missing padding and line breaks."""
    encoded = base64.b64encode(b'hello world!').rstrip(b'=')
    assert base64_decode(encoded[:4] + b'\n' + encoded[4:]) == (
        b'hello world!'
    )


def test_gravatar() -> None:
    """The MD5 of the email address builds the Gravatar URL."""
    assert email_md5('a@b.cl') == '9912467c575f5763cc6be100baf86037'
    assert gravatar_url('a@b.cl') == (
        'https://gravatar.com/avatar/9912467c575f5763cc6be100baf86037'
    )


@pytest.mark.parametrize(
    ('value', 'decimal_digits', 'locale', 'expected'),
    [
        (1234567.891, None, 'es-cl', '1.234.568'),
        (1234567.891, True, 'es_CL', '1.234.567,89'),
        ('1234.5', 1, 'en-us', '1,234.5'),
        (2.5, 0, 'es_CL', '3'),
        (None, 2, 'es_CL', '0'),
        ('abc', 2, 'es_CL', 'abc'),
        (1.5, -1, 'es_CL', '1.5'),
        (1.5, '2', 'es_CL', '1.5'),
        (1.5, 2, 'xx_YY', '1.50'),
        (float('inf'), 2, 'es_CL', 'Infinity'),
    ],
)
def test_format_number(
    value: object, decimal_digits: object, locale: str, expected: str
) -> None:
    """Formatting with locale separators, and unformatted cases."""
    assert format_number(value, decimal_digits, locale) == expected


def _log_one_per_level(log: MemoryLogging) -> None:
    """Log one message per level (function that calls the log)."""
    log.debug('d')
    log.info('i', args={'x': 1}, data=[1])
    log.warning('w', category='other')
    log.error('e')
    log.critical('c')


def test_in_memory_log() -> None:
    """Keeps messages from the given level and records the caller."""
    log = MemoryLogging(category='cat')
    _log_one_per_level(log)
    messages = log.get_all()
    assert [m.level_name for m in messages] == [
        'INFO',
        'WARNING',
        'ERROR',
        'CRITICAL',
    ]
    assert {m.function_name for m in messages} == {'_log_one_per_level'}
    assert {m.module for m in messages} == {__name__}
    assert [m.category for m in messages] == ['cat', 'other', 'cat', 'cat']
    assert log.get_all(as_dict=True)[0]['args'] == {'x': 1}
    assert str(messages[0]).endswith(
        f'cat INFO: i [{__name__}:{messages[0].line_number}]'
    )
    assert log.flush(as_dict=True)[0]['message'] == 'i'
    assert log.flush() == []


def test_log_debug_level() -> None:
    """With DEBUG level all messages are kept."""
    log = MemoryLogging(MemoryLogging.DEBUG)
    _log_one_per_level(log)
    assert len(log.flush()) == MESSAGES_PER_LEVEL


def test_log_as_dict_is_keyword_only() -> None:
    """``as_dict`` of ``get_all()`` and ``flush()`` is keyword-only."""
    for method in (MemoryLogging.get_all, MemoryLogging.flush):
        parameter = inspect.signature(method).parameters['as_dict']
        assert parameter.kind is inspect.Parameter.KEYWORD_ONLY


def test_log_message_created_directly() -> None:
    """A message created directly uses the ``general`` category."""
    message = LogMessage(MemoryLogging.WARNING, 'm', caller_level=-2)
    assert message.category == 'general'
    assert message.to_dict()['level_name'] == 'WARNING'
    with pytest.raises(KeyError):
        _ = LogMessage(NON_STANDARD_LEVEL, 'm').level_name
