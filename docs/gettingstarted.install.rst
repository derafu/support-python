Installation and upgrade
========================

derafu-support requires Python 3.13 or newer; it is tested on Python 3.13,
3.14 and 3.15.

Install it in a virtual environment with pip:

.. code:: shell

    python3 -m venv venv
    source venv/bin/activate
    pip install derafu-support

Upgrade it with pip:

.. code:: shell

    pip install derafu-support --upgrade

The package installs its only dependency, ``Babel``, used by
``format_number()``.
