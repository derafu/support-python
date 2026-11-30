Unit tests
==========

The tests use pytest and are in ``tests/``. They do not need any
configuration or external service.

Run all the tests from the root of the project:

.. code:: shell

    make test

To run a single test file, a single test, or the tests whose name matches
an expression, call pytest from the environment:

.. code:: shell

    venv/bin/pytest tests/test_dates.py
    venv/bin/pytest tests/test_otros.py::test_format_number
    venv/bin/pytest -k is_set

The tests are grouped by module:

- ``tests/test_dates.py``: periods (previous, next, ranges, first and last
  day, validation), date normalization, adding and counting days, and month
  names.
- ``tests/test_dictionaries.py``: ``is_empty()`` and ``is_set()`` (including
  key paths and their errors), ``merge()``, and the JSON and CSV files.
- ``tests/test_otros.py``: base64 decoding, Gravatar, ``format_number()``
  and the in-memory log (levels, categories and the caller of each message).

They also check the public contract: the boolean options are keyword-only
and ``is_empty()`` and ``is_set()`` raise the same ``NotIndexableError``.
