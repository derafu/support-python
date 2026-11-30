"""Exceptions shared by several modules of the library."""


class NotIndexableError(TypeError):

    """
    A value along a key path cannot be indexed with a key.

    Raised by ``is_empty()`` and ``is_set()``. It is the ``TypeError``
    previously raised when indexing, for example, a string or a number.
    """

    def __init__(self, value_type: type) -> None:
        """
        Create the error with the type of the value.

        :param value_type: Type of the value that cannot be indexed.
        """
        super().__init__(
            f"'{value_type.__name__}' object cannot be indexed with a key"
        )
