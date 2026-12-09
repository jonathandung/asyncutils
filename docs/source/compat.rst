Compatibility
=============

Python versions
---------------

We always support all actively maintained versions of Python (the latest stable minor
and the one before). We will begin supporting all non-EOL Python versions (5 minor
versions in total) in version 4.4.

Our compatibility layer currently backports the :data:`~functools.Placeholder` support in
:func:`functools.partial`. The latter performs slower than its built-in C-accelerated
counterpart.

See :pep:`602` for a detailed explanation of the Python release cycle, and the
`status of Python versions <https://devguide.python.org/versions>`__.

Support matrix
--------------

================== ===============
asyncutils version CPython version
================== ===============
6.0 - 6.11         3.14+
1.4 - 5.7          3.13+
1.0 - 1.3          3.12+
================== ===============
