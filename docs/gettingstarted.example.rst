Examples
========

Each module is imported on its own. These examples show the main functions
of each one; the :doc:`API reference <modules>` describes all of them.

Periods and dates
-----------------

A period is an integer with the year and the month, ``YYYYMM``. Dates are
strings in ``YYYY-MM-DD`` format.

.. code-block:: python

    from derafu_support import dates

    dates.period_current()                    # for example 202611
    dates.period_previous(202601)             # 202512
    dates.period_next(202612)                 # 202701
    dates.period_range(202611, 202702)        # [202611, 202612, 202701, 202702]
    dates.period_first_day(202402)            # '2024-02-01'
    dates.period_last_day(202402)             # '2024-02-29'
    dates.period_valid(202613)                # False: there is no month 13

    dates.date_normalize('31/12/2026')        # '2026-12-31'
    dates.date_normalize('01/02/2026 10:30')  # '2026-02-01 10:30'
    dates.date_add_days(30, '2026-11-15')     # '2026-12-15'
    dates.date_count_days('2026-01-01', '2026-03-01')   # 59

Without a period or a date, the functions use the current one, in the local
time zone of the system.

Month names are in Spanish:

.. code-block:: python

    dates.month_from_string('Marzo')   # '03'
    dates.month_from_number(12)        # 'diciembre'
    dates.month_from_index(0)          # 'enero'

Merging dictionaries
--------------------

:func:`~derafu_support.dictionary_merge.merge` merges the second dictionary
into the first one, recursively. Nested dictionaries are merged; any other
value, including lists, is replaced:

.. code-block:: python

    from derafu_support.dictionary_merge import merge

    config = {'db': {'host': 'localhost', 'port': 5432}, 'tags': ['a']}
    merge(config, {'db': {'port': 6543}, 'tags': ['b'], 'debug': True})
    # {'db': {'host': 'localhost', 'port': 6543}, 'tags': ['b'], 'debug': True}

The first dictionary is modified and also returned.

JSON and CSV files
------------------

.. code-block:: python

    from derafu_support.dictionary_file_operations import (
        dict_load_from_csv,
        dict_save_to_csv,
        dict_save_to_json,
    )

    rows = [{'sku': 'A-1', 'qty': 2}, {'sku': 'B-7', 'qty': 1}]

    dict_save_to_json('rows.json', rows, sort_keys=True, indent=2)
    dict_save_to_csv('rows.csv', rows)        # columns separated by ";"
    dict_load_from_csv('rows.csv')
    # [{'sku': 'A-1', 'qty': '2'}, {'sku': 'B-7', 'qty': '1'}]

Files are written and read as UTF-8. Values read from a CSV file are
strings. ``sort_keys`` and ``indent`` are keyword-only.

Empty values and defined keys
-----------------------------

:func:`~derafu_support.is_empty.is_empty` decides whether a value is
"empty" with rules for each type: ``None``, ``''``, ``'0'``, ``'0.0'``,
``0``, ``False`` and empty collections are empty. With a key, or a path of
keys, it checks a value inside a dictionary:

.. code-block:: python

    from derafu_support.is_empty import is_empty

    is_empty('0')                      # True
    is_empty([])                       # True
    is_empty('text')                   # False
    is_empty({'a': {'b': 0}}, 'a.b')   # True
    is_empty({'a': {}}, 'a.b')         # True: the key does not exist

:func:`~derafu_support.is_set.is_set` tells whether a path of keys exists
and its value is not ``None``:

.. code-block:: python

    from derafu_support.is_set import is_set

    data = {'a': {'b': 1, 'c': None}}
    is_set(data, 'a.b')   # True
    is_set(data, 'a.c')   # False: the value is None
    is_set(data, 'a.x')   # False: the key does not exist

In-memory log
-------------

:class:`~derafu_support.log.MemoryLogging` keeps the messages in a list,
together with who logged them (module, file, line and function). It is
useful to collect what happened during a process and return it or store it
at the end:

.. code-block:: python

    from derafu_support.log import MemoryLogging

    log = MemoryLogging(category='billing')

    def sync_orders() -> None:
        log.debug('starting')   # not kept: the default level is INFO
        log.info('orders synced', args={'count': 3})
        log.error('order rejected', data={'order': 1042})

    sync_orders()

    for message in log.get_all():
        print(message)
    # 2026-11-27 15:05:39 billing INFO: orders synced [__main__:7]
    # 2026-11-27 15:05:39 billing ERROR: order rejected [__main__:8]

    log.get_all(as_dict=True)   # the messages as dictionaries
    log.flush()                 # returns the messages and empties the log

``args`` and ``data`` are stored with the message; they are not
interpolated into it. Use ``MemoryLogging(MemoryLogging.DEBUG)`` to keep
every message.

Number formatting
-----------------

:func:`~derafu_support.number_format.format_number` formats a number with
the thousands and decimal separators of a locale (``es_CL`` by default),
rounding half up:

.. code-block:: python

    from derafu_support.number_format import format_number

    format_number(1234567.891)                 # '1.234.568'
    format_number(1234567.891, True)           # '1.234.567,89'
    format_number('1234.5', 1, 'en_US')        # '1,234.5'
    format_number(2.5)                         # '3'
    format_number(None)                        # '0'
    format_number('abc')                       # 'abc': not a number

Gravatar and base64
-------------------

.. code-block:: python

    from derafu_support.encoding import base64_decode
    from derafu_support.gravatar import gravatar_url

    gravatar_url('user@example.com')
    # 'https://gravatar.com/avatar/b58996c504c5638798eb6b511e6f49af'

    base64_decode(b'aGVsbG8gd29ybGQ')   # b'hello world': padding is optional

Exceptions
----------

All the exceptions of the library are subclasses of built-in exceptions, so
existing ``except`` clauses keep working:

============================================================  ==================  =================================================
Exception                                                     Subclass of         Raised by
============================================================  ==================  =================================================
:class:`~derafu_support.is_empty.UnsupportedTypeError`        ``AttributeError``  ``is_empty()`` with a type it cannot check.
:class:`~derafu_support.is_set.NotADictionaryError`           ``AttributeError``  ``is_set()`` when the value is not a dictionary.
:class:`~derafu_support.is_set.KeysRequiredError`             ``AttributeError``  ``is_set()`` without keys.
:class:`~derafu_support.exceptions.NotIndexableError`         ``TypeError``       ``is_empty()`` and ``is_set()`` when a value of the
                                                                                  path cannot be indexed with a key.
============================================================  ==================  =================================================

``NotADictionaryError`` and ``KeysRequiredError`` share the base class
:class:`~derafu_support.is_set.IsSetArgumentError`.
